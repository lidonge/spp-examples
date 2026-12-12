import { PrismaClient, type Prisma } from "@prisma/client";
import { createInterface } from "node:readline";
import { PointsService } from "./core/service.js";
import {
    AlreadyReversedError, CannotReverseError, InsufficientBalanceError, TransactionNotFoundError,
} from "./core/types.js";

type Unit = "earn" | "redeem" | "expire" | "reverse";
type Mode = "NONE" | "PER_LOT" | "INACTIVITY";
type Kind = "EARN" | "REDEEM" | "REVERSE" | "MISSING" | "FOREIGN";
interface Lot {
    bucketCode: number;
    pointsBefore: number;
    opened: string;
    expiresOn: string | null;
    sourceOriginal: boolean;
}
interface Rule {
    active: boolean;
    purchase: boolean;
    startsOn?: string;
    endsOn?: string;
    tier?: string;
    channel?: string;
    hasMin?: boolean;
    hasMax?: boolean;
    hasEqual?: boolean;
    minSpend?: number;
    maxSpend?: number;
    equalSpend?: number;
    multiplier: number;
}
interface Wallet {
    today: string;
    expiryMode: Mode;
    months: number;
    changeDay: string;
    lastActivity: string | null;
    holdDays: number;
    tier?: string;
    channel?: string;
    hasSpend?: boolean;
    spend?: number;
    requested: number;
    balanceBefore: number;
    debtBefore: number;
    pendingBefore: number;
    earned: number;
    redeemed: number;
    replaying: boolean;
    replayAmount: number;
    replayBalance: number;
    originalKind: Kind;
    originalAmount: number;
    originalPending: boolean;
    originalClaimed: boolean;
    lots: Lot[];
    rules: Rule[];
}
interface Fixture {
    id: string;
    unit: Unit;
    data: Wallet;
}

const RealDate = Date;
let clock = new RealDate();
globalThis.Date = new Proxy(RealDate, {
    construct(target, args) { return Reflect.construct(target, args.length ? args : [clock]); },
    get(target, key, receiver) {
        return key === "now" ? () => clock.getTime() : Reflect.get(target, key, receiver);
    },
});
const timestamp = (day: string) => new RealDate(day + "T00:00:00.000Z");
const dayOrNull = (day?: string | null) => day ? timestamp(day) : null;
const isoDay = (value?: Date | null) => value?.toISOString().slice(0, 10) ?? null;

const db = new PrismaClient();
const points = new PointsService(db);
const foreignProgram = "foreign-reference-program";

function ruleRow(programId: string, rule: Rule): Prisma.PointRuleCreateManyInput {
    const conditions: Prisma.InputJsonObject = {
        ...(rule.tier ? { tier: rule.tier } : {}),
        ...(rule.channel ? { channel: rule.channel } : {}),
        ...((rule.hasMin || rule.hasMax || rule.hasEqual) ? {
            spend: {
                ...(rule.hasMin ? { $gte: rule.minSpend! } : {}),
                ...(rule.hasMax ? { $lte: rule.maxSpend! } : {}),
                ...(rule.hasEqual ? { $eq: rule.equalSpend! } : {}),
            },
        } : {}),
    };
    return {
        programId, eventType: rule.purchase ? "purchase" : "signup", isActive: rule.active,
        multiplier: rule.multiplier, startsAt: dayOrNull(rule.startsOn), endsAt: dayOrNull(rule.endsOn),
        conditions,
    };
}

async function run({ id, unit, data }: Fixture) {
    clock = timestamp(data.today);
    const programId = "program-" + id;
    const memberId = "member-" + id;
    const accountId = "account-" + id;
    const originalId = "original-" + id;
    const adminUserId = "admin-" + id;
    const idempotencyKey = "operation-" + id;
    const lotIds = new Map(data.lots.map(lot => ["lot-" + id + "-" + lot.bucketCode, lot.bucketCode]));
    await db.program.create({ data: {
        id: programId, name: id, holdDays: data.holdDays, expiryMode: data.expiryMode,
        expiryMonths: data.months, expiryChangedAt: timestamp(data.changeDay),
        members: { create: {
            id: memberId, pointAccount: { create: {
                id: accountId, programId, balance: data.balanceBefore, debt: data.debtBefore,
                pendingBalance: data.pendingBefore, totalEarned: data.earned,
                totalRedeemed: data.redeemed, lastActivityAt: dayOrNull(data.lastActivity),
            } },
        } },
    } });
    await db.pointLot.createMany({ data: data.lots.map(lot => ({
        id: "lot-" + id + "-" + lot.bucketCode, accountId, programId,
        sourceTxId: lot.sourceOriginal && unit === "reverse" && data.originalKind === "EARN" && !data.originalPending
            ? originalId : null,
        remaining: lot.pointsBefore, originalAmount: lot.pointsBefore || 1,
        createdAt: timestamp(lot.opened), expiresAt: dayOrNull(lot.expiresOn),
    })) });
    if (data.rules.length) await db.pointRule.createMany({ data: data.rules.map(rule => ruleRow(programId, rule)) });

    if (unit === "reverse" && data.originalKind !== "MISSING") {
        await db.pointTransaction.create({ data: {
            id: originalId, accountId, programId: data.originalKind === "FOREIGN" ? foreignProgram : programId,
            type: data.originalKind === "FOREIGN" ? "EARN" : data.originalKind,
            amount: data.originalAmount, balanceAfter: data.balanceBefore, source: "fixture",
            idempotencyKey: originalId, settledAt: data.originalPending ? null : clock,
            reversedById: data.originalClaimed ? "previous-reversal-" + id : null,
        } });
        await db.adminUser.create({ data: {
            id: adminUserId, programId, name: "Fixture", email: adminUserId + "@example.test", passwordHash: "fixture",
        } });
    }
    if (data.replaying) {
        await db.pointTransaction.create({ data: {
            id: "prior-" + id, accountId, programId, type: unit.toUpperCase() as "EARN" | "REDEEM" | "REVERSE",
            amount: data.replayAmount, balanceAfter: data.replayBalance, source: "fixture", idempotencyKey,
            settledAt: clock,
        } });
    }

    let status = "APPLIED";
    let amount = 0;
    let multiplier = 0;
    let reportedBalance = 0;
    let writtenId: string | undefined;
    try {
        if (unit === "earn" || unit === "redeem") {
            const input = { programId, memberId, amount: data.requested, idempotencyKey, source: "fixture" };
            if (unit === "earn") {
                const metadata = {
                    ...(data.tier ? { tier: data.tier } : {}),
                    ...(data.channel ? { channel: data.channel } : {}),
                    ...(data.hasSpend ? { spend: data.spend } : {}),
                };
                const earned = await points.earn({ ...input, metadata });
                multiplier = earned.multiplier;
                amount = earned.amount;
                reportedBalance = earned.balanceAfter;
                status = earned.idempotent ? "REPLAYED" : status;
                if (!earned.idempotent) writtenId = earned.transactionId;
            } else {
                const redeemed = await points.redeem(input);
                amount = redeemed.amount;
                reportedBalance = redeemed.balanceAfter;
                status = redeemed.idempotent ? "REPLAYED" : status;
                if (!redeemed.idempotent) writtenId = redeemed.transactionId;
            }
        } else if (unit === "expire") {
            amount = await points.expire(programId, clock);
        } else {
            const reversed = await points.reverse(programId, originalId, "fixture refund", adminUserId, idempotencyKey);
            amount = reversed.amountReversed;
            if (reversed.reversalId === "prior-" + id) status = "REPLAYED";
            else writtenId = reversed.reversalId;
        }
    } catch (error) {
        if (error instanceof InsufficientBalanceError) status = "INSUFFICIENT";
        else if (error instanceof TransactionNotFoundError) status = "NOT_FOUND";
        else if (error instanceof CannotReverseError) status = "CANNOT_REVERSE";
        else if (error instanceof AlreadyReversedError) status = "ALREADY_REVERSED";
        else throw error;
    }

    const account = await db.pointAccount.findUniqueOrThrow({ where: { id: accountId } });
    const finalLots = await db.pointLot.findMany({ where: { accountId } });
    const lots = finalLots.map(lot => {
        const bucketCode = lotIds.get(lot.id);
        if (bucketCode !== undefined) return { bucketCode, points: lot.remaining, expiresOn: isoDay(lot.expiresAt) };
        if (!writtenId || lot.sourceTxId !== writtenId) throw new Error("Unexpected lot " + lot.id);
        return { bucketCode: 3, points: lot.remaining, expiresOn: isoDay(lot.expiresAt) };
    }).sort((a, b) => a.bucketCode - b.bucketCode);
    const transactions = await db.pointTransaction.findMany({
        where: { accountId, id: { notIn: [originalId, "prior-" + id] } },
    });
    const entries = transactions.map(entry => ({
        bucketCode: entry.idempotencyKey.startsWith("expire-lot-")
            ? lotIds.get(entry.idempotencyKey.slice("expire-".length)) : 0,
        kind: entry.type, amount: entry.amount, balanceAfter: entry.balanceAfter,
        settled: entry.settledAt !== null, availableOn: isoDay(entry.availableAt),
    })).sort((a, b) => a.bucketCode! - b.bucketCode!);

    const auditRows = await db.auditLog.findMany({ where: { programId, action: "REVERSE_TRANSACTION" } });
    if (auditRows.length > 1) throw new Error("Unexpected duplicate reversal audit");
    return { id, unit, result: {
        status, amount, multiplier, reportedBalance, balance: account.balance,
        debt: account.debt, pending: account.pendingBalance, earned: account.totalEarned,
        redeemed: account.totalRedeemed, audit: auditRows.length === 1, lots, entries,
    } };
}

async function main() {
    await db.program.create({ data: { id: foreignProgram, name: foreignProgram } });
    const lines = createInterface({ input: process.stdin, crlfDelay: Infinity });
    let count = 0;
    for await (const line of lines) {
        const fixture: Fixture = JSON.parse(line);
        try {
            console.log(JSON.stringify(await run(fixture)));
        } catch (error) {
            throw new Error("Oracle fixture " + fixture.id, { cause: error });
        }
        if (++count % 1200 === 0) console.error("Original cases run: " + count);
    }
}

main().catch(error => {
    console.error(error);
    process.exitCode = 1;
}).finally(() => db.$disconnect());
