package shop.cart;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.math.BigDecimal;
import org.junit.jupiter.api.RepeatedTest;

/** Fixture source for the walker: an integration test named by the Failsafe convention. */
class CartRepositoryIT {

    @RepeatedTest(3)
    @csd.intent.Intent("INT-CART-004")
    void storedCartReadsBackWithItsLines() {
        CartRepository repository = new InMemoryCartRepository();
        Cart cart = new Cart();
        cart.add("apple", 1, BigDecimal.ONE);
        repository.save("c-1", cart);
        assertEquals(cart.lines(), repository.find("c-1").orElseThrow().lines());
    }
}
