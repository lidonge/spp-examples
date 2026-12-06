package demo.genapp;

import java.sql.Connection;

/** A visitor's private GENAPP database plus activity bookkeeping. */
final class Session {
    final String id;
    Connection db;
    volatile long lastUsed = System.currentTimeMillis();
    volatile int operations;

    Session(String id) { this.id = id; }
}
