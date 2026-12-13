package org.eclipse.microprofile.openapi.annotations.media;

import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;

/** Stand-in for the OpenAPI annotation used on the upstream justification records. */
@Retention(RetentionPolicy.SOURCE)
public @interface Schema {
    String description() default "";

    Class<?>[] oneOf() default {};

    Class<?>[] allOf() default {};
}
