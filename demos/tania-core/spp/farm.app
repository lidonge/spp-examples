domain farm;

application farmApp {
    environment testing {
        deploy farm;
        transactions { mode: LOCAL; resource: farmResource; }
    }
}
transactions { default at resource farmResource; }
tables entities {
    table PLOTS(Plot) { primarykey(Plot.area); }
}
header requestContext { unique String globalSerialNumber; }
header responseContext { String status; }
scope {
    local(in requestContext, out responseContext) {
        sowBatch;
        moveCrop;
        harvestCrop;
        dumpCrop;
    }
}
