package shop.cart;

import csd.intent.Intent;
import org.junit.jupiter.api.Test;

/** Fixture source for the walker: a file whose name is no test name is never read. */
class CartSupport {

    @Test
    @Intent("INT-CART-905")
    void markerInAFileThatIsNoTestFile() {}
}
