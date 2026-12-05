package demo.carddemo;

/** A visitor's sandbox plus its sign-on state and activity time. */
final class Session {
    final String id;
    final Data data = new Data();
    volatile String user;
    volatile String userType;
    volatile long lastUsed = System.currentTimeMillis();
    volatile int operations;

    Session(String id) { this.id = id; }
}
