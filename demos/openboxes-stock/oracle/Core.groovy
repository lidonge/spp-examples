package org.pih.warehouse.core

import org.pih.warehouse.inventory.Inventory

class Location {
    String id, name
    Inventory inventory
    boolean managedLocally = true
    boolean warehouse = true
    boolean onHold
    boolean isWarehouse() { warehouse }
    boolean isOnHold() { onHold }
}

class ReasonCode {}
