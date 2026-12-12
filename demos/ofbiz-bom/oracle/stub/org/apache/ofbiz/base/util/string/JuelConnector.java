package org.apache.ofbiz.base.util.string;

import jakarta.el.ExpressionFactory;

/** Build-time stand-in for the JUEL connector (tools/build-oracle.sh does not resolve the activiti-juel-jakarta jar). The BOM classes never evaluate an expression. */
public final class JuelConnector {
    private JuelConnector() { }
    public static ExpressionFactory newExpressionFactory() {
        return null;
    }
}
