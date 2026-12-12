import static java.math.BigDecimal.ZERO;
import static java.util.Collections.emptyList;
import static org.apache.fineract.organisation.monetary.domain.MonetaryCurrency.fromApplicationCurrency;
import static org.apache.fineract.organisation.workingdays.domain.RepaymentRescheduleType.MOVE_TO_NEXT_WORKING_DAY;
import static org.apache.fineract.portfolio.common.domain.DayOfWeekType.INVALID;
import static org.apache.fineract.portfolio.loanaccount.loanschedule.domain.LoanScheduleType.CUMULATIVE;
import static org.apache.fineract.portfolio.loanproduct.domain.LoanPreCloseInterestCalculationStrategy.NONE;
import static org.apache.fineract.portfolio.loanproduct.domain.RepaymentStartDateType.DISBURSEMENT_DATE;

import java.io.*;
import java.math.*;
import java.nio.file.*;
import java.time.LocalDate;
import java.util.*;
import org.apache.fineract.infrastructure.businessdate.domain.BusinessDateType;
import org.apache.fineract.infrastructure.core.domain.FineractPlatformTenant;
import org.apache.fineract.infrastructure.core.service.ThreadLocalContextUtil;
import org.apache.fineract.organisation.monetary.domain.*;
import org.apache.fineract.organisation.monetary.mapper.CurrencyMapper;
import org.apache.fineract.organisation.workingdays.domain.WorkingDays;
import org.apache.fineract.portfolio.common.domain.*;
import org.apache.fineract.portfolio.loanaccount.data.HolidayDetailDTO;
import org.apache.fineract.portfolio.loanaccount.domain.LoanTransactionRepository;
import org.apache.fineract.portfolio.loanaccount.loanschedule.domain.*;
import org.apache.fineract.portfolio.loanproduct.domain.*;
import org.mockito.Mockito;

/** Runs the original Fineract cumulative schedule generators on cases (TSV) and prints schedule rows. No server. */
public class Oracle {
    static MathContext MC; // production: MoneyHelper.getMathContext() = 19 digits, tenant rounding HALF_EVEN

    public static void main(String[] a) throws Exception {
        ThreadLocalContextUtil.setTenant(new FineractPlatformTenant(1L, "default", "Default", "Asia/Kolkata", null));
        ThreadLocalContextUtil.setBusinessDates(new HashMap<>(new EnumMap<>(Map.of(BusinessDateType.BUSINESS_DATE, LocalDate.of(2024, 1, 1)))));
        MoneyHelper.initializeTenantRoundingMode("default", 6); MC = MoneyHelper.getMathContext();
        ApplicationCurrency cur = new ApplicationCurrency("USD", "US Dollar", 2, 0, "currency.USD", "$");
        PrintStream out = new PrintStream(new FileOutputStream(a[1]));
        for (String line : Files.readAllLines(Path.of(a[0]))) {
            if (line.isBlank() || line.startsWith("#")) continue;
            // id principal rate n every freq amort method calcperiod dim diy disbursed
            String[] f = line.trim().split("\\s+");
            try {
                PeriodFrequencyType freq = PeriodFrequencyType.valueOf(f[5]);
                LocalDate d = LocalDate.parse(f[11]);
                Money principal = Money.of(fromApplicationCurrency(cur), new BigDecimal(f[1]));
                BigDecimal rate = new BigDecimal(f[2]);
                int n = Integer.parseInt(f[3]), every = Integer.parseInt(f[4]);
                HolidayDetailDTO h = new HolidayDetailDTO(false, emptyList(),
                        new WorkingDays("FREQ=WEEKLY;INTERVAL=1;BYDAY=MO,TU,WE,TH,FR,SA,SU", MOVE_TO_NEXT_WORKING_DAY.getValue(), false, false), false, false);
                InterestMethod im = InterestMethod.valueOf(f[7]);
                LoanApplicationTerms t = LoanApplicationTerms.assembleFrom(cur.toData(), n * every, freq, n, every, freq, null, null, null, INVALID,
                        AmortizationMethod.valueOf(f[6]), im, rate, PeriodFrequencyType.MONTHS, rate, InterestCalculationPeriodMethod.valueOf(f[8]), false,
                        principal, d, null, null, null, null, null, null, null,
                        Money.of(fromApplicationCurrency(cur), ZERO), false, null, emptyList(), null, null, DaysInMonthType.valueOf(f[9]), DaysInYearType.valueOf(f[10]),
                        false, null, null, null, null, null, ZERO, null, NONE, null, ZERO, emptyList(), true, 0, false, h, false,
                        false, false, null, false, false, null, false, DISBURSEMENT_DATE, d, CUMULATIVE,
                        LoanScheduleProcessingType.HORIZONTAL, null, false, null, null, null, false, null, false, null, null, null, false, null,
                        null, null, false, false, null);
                AbstractCumulativeLoanScheduleGenerator g = im == InterestMethod.FLAT
                        ? new CumulativeFlatInterestLoanScheduleGenerator(new DefaultScheduledDateGenerator(), new DefaultPaymentPeriodsInOneYearCalculator(),
                                Mockito.mock(LoanTransactionRepository.class), Mockito.mock(CurrencyMapper.class))
                        : new CumulativeDecliningBalanceInterestLoanScheduleGenerator(new DefaultScheduledDateGenerator(), new DefaultPaymentPeriodsInOneYearCalculator(),
                                Mockito.mock(LoanTransactionRepository.class), Mockito.mock(CurrencyMapper.class));
                LoanScheduleModel m = g.generate(MC, t, new HashSet<>(), h);
                BigDecimal bal = principal.getAmount();
                for (LoanScheduleModelPeriod p : m.getPeriods()) {
                    if (!p.isRepaymentPeriod()) continue;
                    bal = bal.subtract(p.principalDue());
                    out.println(f[0] + "\t" + p.periodNumber() + "\t" + p.periodDueDate() + "\t" + p.principalDue().setScale(2, RoundingMode.HALF_EVEN) + "\t"
                            + p.interestDue().setScale(2, RoundingMode.HALF_EVEN) + "\t" + bal.setScale(2, RoundingMode.HALF_EVEN));
                }
            } catch (Throwable e) {
                out.println(f[0] + "\tERROR\t" + e.getClass().getSimpleName() + ": " + e.getMessage());
            }
        }
        out.close();
    }
}
