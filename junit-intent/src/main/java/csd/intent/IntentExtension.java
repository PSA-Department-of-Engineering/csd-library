package csd.intent;

import java.util.regex.Pattern;
import org.junit.jupiter.api.extension.BeforeEachCallback;
import org.junit.jupiter.api.extension.ExtensionConfigurationException;
import org.junit.jupiter.api.extension.ExtensionContext;

/**
 * Fails a test whose {@link Intent} marker names no claim id or a malformed one.
 *
 * <p>{@link Intent} registers this extension on the method it marks. It checks the ids
 * before the test runs and adds nothing else to the run.
 */
public final class IntentExtension implements BeforeEachCallback {

    private static final Pattern CLAIM_ID = Pattern.compile("INT-[A-Z0-9-]+");

    @Override
    public void beforeEach(ExtensionContext context) {
        context.getTestMethod()
                .map(method -> method.getAnnotation(Intent.class))
                .ifPresent(marker -> validate(marker.value()));
    }

    static void validate(String... claimIds) {
        if (claimIds.length == 0) {
            throw new ExtensionConfigurationException("@Intent requires at least one claim id");
        }
        for (String claimId : claimIds) {
            if (!CLAIM_ID.matcher(claimId).matches()) {
                throw new ExtensionConfigurationException(
                        "@Intent claim id must match INT-[A-Z0-9-]+, got: " + claimId);
            }
        }
    }
}
