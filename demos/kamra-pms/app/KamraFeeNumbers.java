package hotel;

import com.servpp.service.numeric.NumericAdapter;
import java.math.BigDecimal;
import java.math.RoundingMode;

/** Physical arithmetic of Kamra's Python float fee field. */
public final class KamraFeeNumbers implements NumericAdapter<Double> {
    public Double literal(String value) { return Double.valueOf(value); }
    public Double add(Double a, Double b) { return a + b; }
    public Double subtract(Double a, Double b) { return a - b; }
    public Double multiply(Double a, Double b) { return a * b; }
    public Double divide(Double a, Double b) { return a / b; }
    public Double remainder(Double a, Double b) { return a % b; }
    public Double negate(Double value) { return -value; }
    public int compare(Double a, Double b) { return Double.compare(a, b); }

    public Double round(Double value, int places, RoundingMode mode) {
        // Python round(float, ndigits) rounds the exact binary value, ties to even.
        RoundingMode rounding = mode == RoundingMode.HALF_UP ? RoundingMode.HALF_EVEN : mode;
        return new BigDecimal(value).setScale(places, rounding).doubleValue();
    }
}
