package org.pih.warehouse.inventory

import org.pih.warehouse.core.Location
import org.pih.warehouse.product.Product
import org.pih.warehouse.receiving.Receipt

class SilentLog {
    void debug(Object message) {}
    void info(Object message) {}
    void error(Object message, Throwable error) {}
}

class Errors {
    List<String> messages = []
    void reject(String message, Object... ignored) { messages.add(message) }
    void rejectValue(String field, String message, Object... ignored) { messages.add(message) }
}

class Constants {
    static final String ADJUSTMENT_CREDIT_TRANSACTION_TYPE_ID = '3'
    static final String TRANSFER_IN_TRANSACTION_TYPE_ID = '8'
    static final String TRANSFER_OUT_TRANSACTION_TYPE_ID = '9'
}

class TransactionType {
    String id
    TransactionCode transactionCode
    static TransactionType get(String id) {
        assert id in ['3', '8', '9']
        new TransactionType(id: id, transactionCode: id == '9' ? TransactionCode.DEBIT : TransactionCode.CREDIT)
    }
}

class Inventory { Location warehouse }

class InventoryItem {
    String id, lotNumber
    Product product
    Date expirationDate
    LotStatusCode lotStatus
    Errors errors = new Errors()
    static InventoryItem get(String id) { Fixtures.items.catalog.values().find { it.id == id } }
    boolean hasErrors() { !errors.messages.empty }
    boolean save() { true }
}

class ItemLookup {
    Map<List, InventoryItem> catalog = [:]

    InventoryItem findInventoryItemByProductAndLotNumber(Product product, String lot) {
        catalog[[product, lot]]
    }

    InventoryItem upsertInventoryItem(Product product, String lot, Date expiration) {
        if (!catalog[[product, lot]]) {
            catalog[[product, lot]] = new InventoryItem(id: "lot${catalog.size()}",
                product: product, lotNumber: lot, expirationDate: expiration)
        }
        catalog[[product, lot]]
    }
}

class LocalTransfer {
    Transaction sourceTransaction, destinationTransaction
    Errors errors = new Errors()
    static LocalTransfer findBySourceTransaction(Transaction ignored) { null }
    static LocalTransfer findByDestinationTransaction(Transaction ignored) { null }
    boolean save() { Fixtures.save(sourceTransaction) && Fixtures.save(destinationTransaction) }
}

enum TransactionAction { RECEIPT }

class TransactionSource {
    TransactionAction transactionAction
    Receipt receipt
    Shipment shipment
    def requisition
    Location origin, destination
    Errors errors = new Errors()
    boolean save() { true }
}

class Shipment {
    Location origin, destination
    def requisition
    Date actualShippingDate
    List<ShipmentItem> shipmentItems = []
    List<Transaction> incomingTransactions = [], outgoingTransactions = []
    Errors errors = new Errors()
    boolean disableRefresh
    void addToIncomingTransactions(Transaction transaction) { incomingTransactions.add(transaction) }
    void addToOutgoingTransactions(Transaction transaction) { outgoingTransactions.add(transaction) }
    boolean save(Map options = [:]) { true }
    void publishRefreshEvent() {}
}

class ShipmentItem {
    Product product
    String lotNumber
    Location binLocation
    Integer quantity
}

class ProductAvailability {
    InventoryItem inventoryItem
    Integer quantityOnHand, quantityAvailableToPromise
}

class AllocatedItem {
    InventoryItem inventoryItem
    Location binLocation
    Integer quantityAllocated
}

class Fixtures {
    static boolean duplicateTime
    static List<Transaction> saved = []
    static List<TransactionEntry> entries = []
    static ItemLookup items = new ItemLookup()
    static def identifier = [generate: { Transaction ignored -> 'TX' }]

    static void reset(boolean duplicate) {
        duplicateTime = duplicate
        saved.clear()
        entries.clear()
        items.catalog.clear()
    }

    static boolean save(Transaction transaction) {
        if (!saved.contains(transaction)) {
            saved.add(transaction)
            entries.addAll(transaction.transactionEntries)
        }
        true
    }
}
