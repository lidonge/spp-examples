domain hospitality;

tables entities {
    table ROOM_NIGHT(RoomNight) { primarykey(RoomNight.nightKey); }
    table FOLIO_BOOK(FolioBook) { primarykey(FolioBook.folioKey); }
}

scope {
    local {
        assessInventory;
        findRoomNight;
        findFolioBook;
        priceStay;
        estimateFee;
        calculateFolio;
        reserveNights;
        settleFolio;
    }
}
