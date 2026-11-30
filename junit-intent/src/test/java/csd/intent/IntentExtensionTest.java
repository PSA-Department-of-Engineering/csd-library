package csd.intent;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.platform.engine.discovery.DiscoverySelectors.selectClass;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtensionConfigurationException;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.junit.platform.testkit.engine.EngineTestKit;

class IntentExtensionTest {

    @Test
    void acceptsWellFormedClaimIds() {
        assertDoesNotThrow(() -> IntentExtension.validate("INT-001", "INT-CART-001", "INT-A1-B2"));
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "INT-", "int-001", "INT-cart-1", "INT 001", "REQ-001", "INT-001 "})
    void refusesAMalformedClaimId(String claimId) {
        ExtensionConfigurationException refusal =
                assertThrows(ExtensionConfigurationException.class, () -> IntentExtension.validate(claimId));
        assertTrue(refusal.getMessage().endsWith("got: " + claimId));
    }

    @Test
    void refusesAMarkerThatNamesNoClaim() {
        assertThrows(ExtensionConfigurationException.class, () -> IntentExtension.validate());
    }

    @Test
    void aMarkedTestRunsAsItWouldUnmarkedAndAMalformedMarkerFailsItsOwnTest() {
        EngineTestKit.engine("junit-jupiter")
                .selectors(selectClass(MarkedTests.class))
                .execute()
                .testEvents()
                .assertStatistics(stats -> stats.started(6).succeeded(5).failed(1));
    }

    /**
     * Run through the engine by the test above. Maven Surefire's default excludes skip
     * nested classes, so the build's own test run never selects it on its own.
     */
    static class MarkedTests {

        @Test
        @Intent("INT-001")
        void oneClaim() {}

        @Test
        @Intent({"INT-001", "INT-002"})
        void twoClaims() {}

        @ParameterizedTest
        @ValueSource(ints = {1, 2})
        @Intent("INT-003")
        void onceForEachArgument(int argument) {}

        @Test
        void unmarked() {}

        @Test
        @Intent("INT-lowercase")
        void malformed() {}
    }
}
