IBM GENAPP is a CICS insurance sample. It registers customers and maintains motor, endowment, house and commercial policies. The browser runs the converted customer and policy operations and lets you inspect the source, service calls and resulting data changes.

[Open GENAPP](/demo/genapp/) · [GENAPP source](https://github.com/lidonge/spp-examples/tree/main/demos/genapp)

## Try it in the browser

1. Choose **Customer**, then **Add**. Submit the prefilled fields with **Add** below the form. Note the assigned customer number.
2. Choose **Motor policy** and **Add**. Confirm that **Customer Number** is the one you just received. Leave the sample dates filled and submit the form. Note the assigned policy number and open **Database rows changed** to inspect the new records.
3. Choose **Inquire** and submit with the same customer and policy numbers. Then choose **Update**, change the premium and submit. Inquire again to see the revised value. **COBOL vs S++ source** shows the programs involved in the selected operation, and **S++ request / response** shows their calls.
4. Choose **Delete** and submit for the same policy. Inquire again to see **No data was returned.**

## Check the incoming policy request

From `spp/LGAPOL01.spp`.

```spp
atomic calculate decideLGAPOL01(EntryFacts, EntryDecision) {
    if (entryDecision.decision == Decision.CONTINUE && entryFacts.areaLength < PolicyHeaderLength) {
        entryDecision.decision = Decision.RETURN;
        entryDecision.returnCode = ReturnCode.SHORT_AREA;
    }
}
```

The original CICS program receives a fixed-layout message called a COMMAREA. Once the entry checks allow processing to continue, the conversion checks whether that message has room for a policy header. A short message gets a named return code and processing stops.

## Identify an unknown customer

From `spp/LGAPDB01.spp`, inside `decideLGAPDB01`.

```spp
} else if (storeFacts.sql == StoreResult.FOREIGN_KEY) {
    storeDecision.returnCode = ReturnCode.MISSING_CUSTOMER;
} else if (storeFacts.sql != StoreResult.SUCCESS) {
    storeDecision.returnCode = ReturnCode.SQL_ERROR;
} else {
    storeDecision.applyChanges = true;
}
```

Adding a policy requires an existing customer. The calculation translates a foreign-key failure into a specific business result. Other database failures receive the general SQL error code.

## Apply an update only to the expected revision

From `spp/LGUPDB01.spp`, inside `decideLGUPDB01`.

```spp
storeDecision.applyChanges = storeFacts.sql == StoreResult.SUCCESS && storeFacts.matchingRevision;
if (storeFacts.sql == StoreResult.ERROR) {
    storeDecision.returnCode = ReturnCode.SQL_ERROR;
    storeDecision.decision = Decision.RETURN;
}
```

An update is eligible to proceed when the storage lookup succeeded and the stored revision matches the one expected by the update. The calculation makes the conditions for applying the change explicit.

## Report a missing policy after deletion

From `spp/LGIPDB01.spp`, inside `decideLGIPDB01`.

```spp
} else if (storeFacts.sql == StoreResult.NO_ROW) {
    storeDecision.returnCode = ReturnCode.NO_DATA;
} else if (storeFacts.sql != StoreResult.SUCCESS) {
    storeDecision.returnCode = ReturnCode.SQL_ERROR;
```

A lookup with no matching row has a distinct result. After deleting the policy in the browser, the next inquiry follows this branch and the demo displays the no-data message.

## Parity evidence

The repository records **714 independent cases plus four 8-step policy lifecycles**, for **746 compared operations with 0 differences**. The comparator runs the COBOL logic through a COBOL-to-Java translation with simulated CICS and Db2. It compares the full COMMAREA, abnormal termination code and table contents against the S++ run. The native S++ suite separately records **842 passing tests**. [Download the per-program and lifecycle comparisons](/data/verification/genapp-programs.csv).
