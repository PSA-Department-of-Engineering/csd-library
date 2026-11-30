package csd.intent;

import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;
import org.junit.jupiter.api.extension.ExtendWith;

/**
 * Links a JUnit 5 or 6 test method to the CSD intent claims it attests.
 *
 * <pre>{@code
 * @Test
 * @Intent("INT-CART-001")
 * void totalIsTheSumOfItsLines() { ... }
 *
 * @ParameterizedTest
 * @ValueSource(ints = {0, -1})
 * @Intent({"INT-CART-002", "INT-CART-003"})
 * void quantityBelowOneIsRefused(int quantity) { ... }
 * }</pre>
 *
 * <p>The annotation sits beside the test annotation of the method and changes nothing
 * about how the test runs. The csd-intent audit reads it from the source, so each claim
 * id is written as a string literal. {@link IntentExtension} fails a test whose marker
 * names a malformed id.
 */
@Documented
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@ExtendWith(IntentExtension.class)
public @interface Intent {

    /**
     * The claim ids this test attests.
     *
     * @return the claim ids, each of the form {@code INT-[A-Z0-9-]+}
     */
    String[] value();
}
