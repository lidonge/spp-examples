"""Select whole definitions verbatim from the verified upstream tree."""

from pathlib import Path
import subprocess

PIN = "50c8b9556fc0975cd7d6757d82701c329a1b3779"
DOMAIN = "grails-app/domain/org/pih/warehouse/inventory"
INVENTORY = "grails-app/services/org/pih/warehouse/inventory"
SHIPMENT = "grails-app/services/org/pih/warehouse/shipping/ShipmentService.groovy"
RECEIPT = "src/main/groovy/org/pih/warehouse/receiving/ReceiptTransactionManager.groovy"
ENUMS = "src/main/groovy/org/pih/warehouse/inventory"

DEFINITIONS = {
    "InventoryService": (f"{INVENTORY}/InventoryService.groovy", [
        594, 614, 759, 872, 915, 1127, 1146, 1933, 1987, 2064, 2089, 2145, 2209,
    ]),
    "ProductAvailabilityService": (f"{INVENTORY}/ProductAvailabilityService.groovy", [347, 375, 580]),
    "ShipmentService": (SHIPMENT, [1462, 1506]),
    "ReceiptTransactionManager": (RECEIPT, [43, 130]),
    "Transaction": (f"{DOMAIN}/Transaction.groovy", [257]),
    "TransactionEntry": (f"{DOMAIN}/TransactionEntry.groovy", [72]),
}

WHOLE = [
    *(f"{ENUMS}/{name}.groovy" for name in (
        "TransactionCode", "ExpirationFilter", "LotStatusCode", "BinLocationItem",
        "AdjustStockCommand", "TransferStockCommand",
    )),
]

PACKAGE = "package org.pih.warehouse.inventory\n"
IMPORTS = """import grails.validation.ValidationException
import org.apache.commons.lang.StringEscapeUtils
import org.pih.warehouse.core.Location
import org.pih.warehouse.product.Product
import org.pih.warehouse.receiving.Receipt
import org.pih.warehouse.receiving.ReceiptItem
"""

PRELUDES = {
    "InventoryService": """
    def log = new SilentLog()
    private boolean hasTransactionEntriesOnDate(Location location, Date date, List<Product> products) {
        Fixtures.duplicateTime
    }
    private List<TransactionEntry> getTransactionEntriesByInventoryAndProduct(Inventory inventory, List<Product> products) {
        Fixtures.entries.findAll { it.transaction.inventory.is(inventory) && it.inventoryItem.product in products }
    }
    private String generateTransactionNumber(Transaction transaction) { Fixtures.identifier.generate(transaction) }
    private Inventory addInventory(Location location) { throw new AssertionError('Missing fixture inventory') }
""",
    "ProductAvailabilityService": """
    def log = new SilentLog()
    static Map quantities(List<ProductAvailability> rows, ExpirationFilter filter) {
        calculateQuantitiesByExpirationFilter(rows, filter)
    }
""",
    "ShipmentService": """
    def log = new SilentLog()
    def inventoryService = Fixtures.items
    def transactionIdentifierService = Fixtures.identifier
""",
    "ReceiptTransactionManager": """
    def inventoryItemManager = Fixtures.items
    def transactionIdentifierService = Fixtures.identifier
""",
    "Transaction": """
    TransactionType transactionType
    Date transactionDate
    Date dateCreated
    Inventory inventory
    Location source, destination
    def order, requisition, receipt, incomingShipment, outgoingShipment, transactionSource
    String transactionNumber, comment
    boolean disableRefresh
    Errors errors = new Errors()
    List<TransactionEntry> transactionEntries = []

    void addToTransactionEntries(TransactionEntry entry) {
        entry.transaction = this
        transactionEntries.add(entry)
    }
    boolean hasErrors() { !errors.messages.empty }
    boolean save(Map options = [:]) { Fixtures.save(this) }
""",
    "TransactionEntry": """
    InventoryItem inventoryItem
    Location binLocation
    Transaction transaction
    Integer quantity
""",
}

def read(root, path):
    # Read the immutable object, independently of the upstream working tree.
    return subprocess.check_output(["git", "-C", str(root), "show", f"{PIN}:{path}"], text=True)


def select(contents, first):
    lines = contents.splitlines(keepends=True)
    assert lines[first - 1].startswith("    ") and lines[first - 1].rstrip().endswith("{"), (first, lines[first - 1])
    last = next(index + 1 for index in range(first, len(lines)) if lines[index].rstrip() == "    }")
    return "".join(lines[first - 1:last])


def assemble(root, output):
    output.mkdir(parents=True, exist_ok=True)
    for path in WHOLE:
        (output / Path(path).name).write_text(read(root, path))
    for name, (path, spans) in DEFINITIONS.items():
        contents = read(root, path)
        interfaces = " implements Comparable" if name in ("Transaction", "TransactionEntry") else ""
        provenance = f"// OpenBoxes EPL-1.0, {PIN}\n// {path}\n"
        if contents.startswith("/**"):
            provenance += contents[:contents.index("*/") + 2] + "\n"
        methods = "\n".join(select(contents, first) for first in spans)
        (output / f"{name}.groovy").write_text(
            provenance + PACKAGE + IMPORTS + f"\nclass {name}{interfaces} {{\n"
            + PRELUDES[name] + "\n" + methods + "}\n"
        )


if __name__ == "__main__":
    import sys
    assemble(Path(sys.argv[1]), Path(sys.argv[2]))
