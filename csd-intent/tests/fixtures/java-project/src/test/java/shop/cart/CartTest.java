package shop.cart;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import csd.intent.Intent;
import java.math.BigDecimal;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/**
 * Fixture source for the walker. It is read as text and never compiled.
 *
 * <p>A marker in documentation attests nothing:
 * <pre>{@code
 * @Test
 * @Intent("INT-CART-900")
 * void documented() {}
 * }</pre>
 */
class CartTest {

    private static final String NOTE = "@Test @Intent(\"INT-CART-901\") void inAString() {}";

    private static final String BLOCK = """
        @Test
        @Intent("INT-CART-902")
        void inATextBlock() {}
        """;

    private static final char QUOTE = '"';

    @Test
    @Intent("INT-CART-001")
    void totalIsTheSumOfItsLines() {
        Cart cart = new Cart();
        cart.add("apple", 2, new BigDecimal("1.50"));
        cart.add("pear", 1, new BigDecimal("2.00"));
        assertEquals(new BigDecimal("5.00"), cart.total());
    }

    // @Test @Intent("INT-CART-903") void commentedOut() {}

    @ParameterizedTest(name = "quantity {0} is refused")
    @ValueSource(ints = {0, -1, -20})
    @Intent(value = {"INT-CART-002"})
    public void quantityBelowOneIsRefused(int quantity) {
        Cart cart = new Cart();
        assertThrows(IllegalArgumentException.class, () -> cart.add("apple", quantity, BigDecimal.ONE));
    }

    @Nested
    class WhenEmptied {

        @Intent({"INT-CART-001", "INT-CART-003"})
        @DisplayName("an emptied cart (no lines) totals zero")
        @org.junit.jupiter.api.Test
        void emptiedCartTotalsZero() throws Exception {
            Cart cart = new Cart();
            cart.add("apple", 1, BigDecimal.ONE);
            cart.remove("apple");
            assertEquals(BigDecimal.ZERO, cart.total());
        }
    }

    /* A marker on a method no runner collects attests nothing. */
    @Intent("INT-CART-904")
    void helperWithoutATestAnnotation() {}

    /* Nor does one on a method of an anonymous class. */
    private final Runnable callback = new Runnable() {
        @Test
        @Intent("INT-CART-906")
        public void run() {}
    };
}
