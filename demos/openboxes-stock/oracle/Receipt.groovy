package org.pih.warehouse.receiving

import org.pih.warehouse.core.Location
import org.pih.warehouse.inventory.InventoryItem
import org.pih.warehouse.inventory.Shipment
import org.pih.warehouse.product.Product

class Receipt {
    Shipment shipment
    Date actualDeliveryDate
    Set<ReceiptItem> receiptItems = []
}

class ReceiptItem {
    Integer quantityReceived
    InventoryItem inventoryItem
    Product product
    String lotNumber
    Date expirationDate
    Location binLocation
}
