# GC deployment advice for generated matching services

The order-matching figures on the S++ performance page were measured with a fixed-size heap and the G1 collector with adaptive IHOP switched off:

```
-Xms6g -Xmx6g -XX:+UseG1GC -XX:-G1UseAdaptiveIHOP -XX:InitiatingHeapOccupancyPercent=95
```

With the JVM default G1 settings the same service ran about 1.8 times slower on the measured host (AWS c8a.2xlarge, JDK 25 Temurin; 0.88 against 1.56 million orders per second). The generated matcher allocates about 208 bytes per order, so a heap sized well above the live set keeps collections rare. Size the heap to your own order book and measure on your hardware; results vary by about 20% on a cloud host.
