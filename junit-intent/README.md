# junit-intent

**The `@Intent` annotation for JUnit 5 and 6 - links a test method to one or more CSD intent claims.**

> CSD (Cognitive Software Delivery) is a language-agnostic methodology. This runtime is one specific implementation, scoped to Java projects whose tests run on JUnit Jupiter. Sister project to [pytest-intent](../pytest-intent), [vitest-intent](../vitest-intent) and [playwright-intent](../playwright-intent).

## Install

One test dependency, from Maven Central:

```xml
<dependency>
  <groupId>io.github.psa-department-of-engineering</groupId>
  <artifactId>junit-intent</artifactId>
  <version>1.0.0</version>
  <scope>test</scope>
</dependency>
```

Gradle: `testImplementation("io.github.psa-department-of-engineering:junit-intent:1.0.0")`.

It needs Java 17 or newer. It runs on the JUnit Jupiter the project already has (5 or 6): the JUnit API is a provided dependency, so the project's own JUnit version is the one that runs. In a multi-module build, add it to each module whose tests carry markers.

## Use

```java
import csd.intent.Intent;

class CartTest {

    @Test
    @Intent("INT-CART-001")
    void totalIsTheSumOfItsLines() {
        // ...
    }

    // One test attests two claims:
    @ParameterizedTest
    @ValueSource(ints = {0, -1})
    @Intent({"INT-CART-002", "INT-CART-003"})
    void quantityBelowOneIsRefused(int quantity) {
        // ...
    }
}
```

`@Intent` sits beside the method's own test annotation (`@Test`, `@ParameterizedTest`, `@RepeatedTest`, `@TestFactory`, `@TestTemplate`). The test is discovered, run and reported by JUnit exactly as it would be unmarked. Before a marked test runs, the extension the annotation registers ([`IntentExtension`](src/main/java/csd/intent/IntentExtension.java)) checks each claim id against `INT-[A-Z0-9-]+` and fails that test when one is malformed or the marker names none.

## What stays with the auditor

Schema checks (CSD-INTENT-01), orphan detection (a marker that names an unknown claim) and cross-runtime coverage all live in the standalone [`csd-intent`](../csd-intent) CLI. It reads `@Intent` from the test sources, so:

- write each claim id as a string literal in the annotation (the audit leaves a constant or a concatenation unread);
- put the test annotation on the marked method itself (the audit does not follow a composed annotation), and use JUnit Jupiter's: the audit matches it by its simple name, so it also counts a marker beside JUnit 4's `org.junit.Test`, where the claim-id check never runs;
- declare the marked method in the test class or in a nested class marked `@Nested` (a method of any other nested, anonymous or local class is never run, so its marker is not read);
- name the test file as Maven's Surefire and Failsafe plugins expect: `Test*.java`, `*Test.java`, `*Tests.java`, `*TestCase.java`, `IT*.java`, `*IT.java` or `*ITCase.java`.

```bash
pip install csd-intent
csd-intent /path/to/your/project
```

## Build and test the runtime itself

```bash
cd junit-intent
./mvnw verify
```

The build needs a JDK 17 or newer; the wrapper fetches the Maven it pins. Its tests run the extension through the JUnit engine, a marked parameterized test included, and the build makes the sources and javadoc jars Maven Central requires. CI runs it on Java 17 with JUnit 5 and on Java 25 with JUnit 6 (`-Djunit.version=...`).

Releases are cut by release-please and published to Maven Central by the repository's release workflow ([ADR-0005](../docs/adr/0005-maven-central-distribution.md)).

## License

MIT.
