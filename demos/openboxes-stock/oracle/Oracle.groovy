package org.pih.warehouse.inventory

import groovy.json.JsonOutput
import groovy.json.JsonSlurper
import org.pih.warehouse.core.Location
import org.pih.warehouse.core.ReasonCode
import org.pih.warehouse.product.Product
import org.pih.warehouse.receiving.Receipt
import org.pih.warehouse.receiving.ReceiptItem

import java.sql.Connection
import java.sql.DriverManager

class Oracle {
    final JsonSlurper json = new JsonSlurper()
    final InventoryService inventory = new InventoryService()
    final ProductAvailabilityService availability = new ProductAvailabilityService()
    final ShipmentService shipments = new ShipmentService()
    final ReceiptTransactionManager receipts = new ReceiptTransactionManager()

    static void main(String[] args) {
        Connection connection = DriverManager.getConnection('jdbc:h2:mem:openboxesOracle;MODE=MySQL')
        try {
            using(connection.createStatement()) { sql ->
                sql.execute('''CREATE TABLE product_availability (
                    id VARCHAR PRIMARY KEY, version INT, location_id VARCHAR, product_id VARCHAR,
                    product_code VARCHAR, inventory_item_id VARCHAR, lot_number VARCHAR,
                    bin_location_id VARCHAR, bin_location_name VARCHAR, quantity_on_hand INT,
                    quantity_allocated INT, quantity_on_hold INT, quantity_available_to_promise INT,
                    date_created TIMESTAMP, last_updated TIMESTAMP,
                    UNIQUE (location_id, product_id, inventory_item_id, bin_location_id))''')
            }
            Oracle oracle = new Oracle()
            System.in.newReader('UTF-8').eachLine { String line ->
                Map input = oracle.json.parseText(line) as Map
                Fixtures.reset(input.duplicateTime as boolean)
                Map result = input.unit == 'availability' ? oracle.read(input, connection) : oracle.post(input)
                println JsonOutput.toJson(result)
            }
        } finally {
            connection.close()
        }
    }

    private static void using(AutoCloseable resource, Closure block) {
        try {
            block(resource)
        } finally {
            resource.close()
        }
    }

    private static Product product(int code) {
        new Product(id: "product${code}", name: "Product ${code}", productCode: "P${code}")
    }

    private static Location location(String key, boolean hasInventory = true) {
        Location place = new Location(id: key, name: key)
        if (hasInventory) {
            place.inventory = new Inventory(warehouse: place)
        }
        place
    }

    private static void entry(Transaction transaction, InventoryItem item, Location bin, int quantity) {
        transaction.addToTransactionEntries(new TransactionEntry(
            inventoryItem: item, binLocation: bin, quantity: quantity))
    }

    private static void opening(Location place, Location bin, InventoryItem item, int quantity) {
        Transaction seed = new Transaction(inventory: place.inventory, transactionDate: new Date(1),
            dateCreated: new Date(1), transactionType: new TransactionType(transactionCode: TransactionCode.CREDIT))
        entry(seed, item, bin, quantity)
        Fixtures.entries.addAll(seed.transactionEntries)
    }

    private int balance(Location place, Location bin, InventoryItem item, int openingBalance) {
        place.inventory ? inventory.getQuantity(place.inventory, bin, item) : openingBalance
    }

    private Map post(Map input) {
        Product sku = product(1)
        InventoryItem item = Fixtures.items.upsertInventoryItem(sku, 'lot', null)
        boolean transfer = input.unit == 'transfer'
        Location primary = location('primary', input.hasInventory as boolean)
        Location other = input.sameDepot ? primary : location('other', input.otherHasInventory as boolean)
        Location bin = location('bin1', false)
        Location otherBin = input.samePosition ? bin : location('bin2', false)
        primary.warehouse = input.depot as boolean
        int primaryOpening = input.primary
        int otherOpening = input.other
        int units = input.amount
        if (primary.inventory) {
            opening(primary, bin, item, primaryOpening)
        }
        if (transfer && other.inventory && !input.samePosition) {
            opening(other, otherBin, item, otherOpening)
        }

        boolean accepted
        switch (input.unit) {
            case 'posting':
                Shipment shipment = new Shipment(origin: primary, destination: other, actualShippingDate: new Date(10))
                try {
                    if (input.operation == 'receipt') {
                        shipment.origin = other
                        shipment.destination = primary
                        Receipt receipt = new Receipt(shipment: shipment, actualDeliveryDate: new Date(10))
                        receipt.receiptItems.add(new ReceiptItem(quantityReceived: units, product: sku,
                            inventoryItem: input.existingLot ? item : null, lotNumber: item.lotNumber, binLocation: bin))
                        receipts.createInboundTransaction(receipt)
                    } else {
                        shipment.shipmentItems.add(new ShipmentItem(product: sku, lotNumber: item.lotNumber,
                            binLocation: bin, quantity: units))
                        shipments.createOutboundTransaction(shipment)
                    }
                    accepted = true
                } catch (IllegalStateException ex) {
                    if (primary.inventory && (input.operation == 'receipt' || primary.warehouse)) {
                        throw ex
                    }
                    accepted = false
                }
                break
            case 'transfer':
                Transaction transaction = inventory.transferStock(new TransferStockCommand(
                    quantity: units, inventoryItem: item, location: primary, binLocation: bin,
                    otherLocation: other, otherBinLocation: otherBin, transferOut: input.transferOut))
                accepted = !transaction.hasErrors() && Fixtures.saved.size() == 2
                break
            case 'adjustment':
                AdjustStockCommand adjustment = new AdjustStockCommand(newQuantity: units,
                    currentQuantity: primaryOpening, location: primary, inventoryItem: item,
                    binLocation: bin, reasonCode: new ReasonCode(), comment: 'Physical count')
                inventory.adjustStock(adjustment)
                accepted = !adjustment.hasErrors() && Fixtures.saved.size() == 1
                break
            default:
                throw new IllegalArgumentException(input.unit as String)
        }

        int primaryAfter = balance(primary, bin, item, primaryOpening)
        int otherAfter = transfer ? (input.samePosition ? otherOpening : balance(other, otherBin, item, otherOpening))
            : otherOpening - (primaryAfter - primaryOpening)
        [accepted: accepted, primary: primaryAfter, other: otherAfter,
            primaryDelta: primaryAfter - primaryOpening,
            otherDelta: otherAfter - otherOpening]
    }

    private Map read(Map input, Connection connection) {
        assert input.asOf == new Date().format('yyyy-MM-dd')
        Map<Integer, Product> products = input.rows.collectEntries { [(it.product): product(it.product as int)] }
        Map<List, InventoryItem> items = [:]
        Map<Integer, Location> bins = [(0): null]
        Map<List, Map> catalogue = input.slots.collectEntries { [[input.product, it.lot, it.bin]: it] }
        input.slots.each { slot ->
            if (slot.bin && !bins[slot.bin]) {
                bins[slot.bin] = location(slot.bin.toString(), false)
            }
            if (slot.bin) {
                bins[slot.bin].onHold = slot.hold
            }
            items[[input.product, slot.lot]] = new InventoryItem(id: "lot${slot.lot}", lotNumber: slot.lot.toString(),
                product: products[input.product], expirationDate: slot.expiration ? Date.parse('yyyy-MM-dd', slot.expiration) : null,
                lotStatus: slot.recalled ? LotStatusCode.RECALLED : null)
        }
        Map<Integer, Transaction> transactions = [:]
        List<TransactionEntry> rows = input.rows.collect { row ->
            List key = [row.product, row.lot]
            if (!items[key]) {
                items[key] = new InventoryItem(id: "product${row.product}:lot${row.lot}",
                    lotNumber: row.lot.toString(), product: products[row.product])
            }
            if (row.bin && !bins[row.bin]) {
                bins[row.bin] = location(row.bin.toString(), false)
            }
            if (!transactions[row.transactionNumber]) {
                transactions[row.transactionNumber] = new Transaction(transactionDate: new Date(row.transactionNumber.intdiv(3) * 1000L),
                    dateCreated: new Date(row.transactionNumber * 1000L),
                    transactionType: new TransactionType(transactionCode: TransactionCode.valueOf(row.kind)))
            }
            Transaction transaction = transactions[row.transactionNumber]
            assert transaction.transactionType.transactionCode.name() == row.kind
            entry(transaction, items[key], bins[row.bin], row.quantity as int)
            transaction.transactionEntries.last()
        }
        List<BinLocationItem> onHand = inventory.getQuantityByBinLocation(rows, true).findAll {
            it.product.is(products[input.product])
        }
        List<AllocatedItem> picks = input.picks.collect {
            assert catalogue.containsKey([input.product, it.lot, it.bin])
            new AllocatedItem(inventoryItem: items[[input.product, it.lot]], binLocation: bins[it.bin], quantityAllocated: it.quantity)
        }

        Map<String, InventoryItem> itemsById = items.values().collectEntries { [(it.id): it] }
        List<ProductAvailability> records = []
        List<Map> result = []
        Location facility = location('availability')
        using(connection.createStatement()) { sql ->
            sql.executeUpdate('DELETE FROM product_availability')
            availability.transformBinLocations(onHand, picks).each { row ->
                sql.executeUpdate(availability.generateInsertStatement(facility, row))
            }
            using(sql.executeQuery('''SELECT lot_number, bin_location_id, inventory_item_id, quantity_on_hand,
                quantity_allocated, quantity_on_hold, quantity_available_to_promise
                FROM product_availability''')) { rs ->
                while (rs.next()) {
                    int bin = rs.getString(2)?.toInteger() ?: 0
                    records.add(new ProductAvailability(inventoryItem: itemsById[rs.getString(3)],
                        quantityOnHand: rs.getInt(4), quantityAvailableToPromise: rs.getInt(7)))
                    result.add([lot: rs.getString(1).toInteger(), bin: bin, onHand: rs.getInt(4),
                        allocated: rs.getInt(5), held: rs.getInt(6), available: rs.getInt(7)])
                }
            }
        }
        Map totals = ProductAvailabilityService.quantities(records, ExpirationFilter.valueOf(input.policy))
        [slots: result.sort { a, b -> a.lot <=> b.lot ?: a.bin <=> b.bin }, onHand: totals.quantityOnHand,
            available: totals.finalQuantityAvailableToPromise + totals.expiredQuantityAvailableToPromise,
            afterExpiry: totals.finalQuantityAvailableToPromise, expired: totals.expiredQuantityAvailableToPromise]
    }
}
