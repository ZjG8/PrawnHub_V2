package com.example.prawnhub_v2;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;
import java.nio.file.Files;
import java.nio.file.Paths;

import org.junit.Test;

public class GrowthResearchDiagnosticsTest {
    private static final String DATASET_HASH = "48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3";

    @Test public void formatsCandidateFitsAsInSampleDiagnosticsNotPredictions() throws Exception {
        GrowthResearchDiagnostics diagnostics = parse(validProperties());

        String text = diagnostics.formatForDoc(49);

        assertTrue(text.contains("prawnhub-continuous-sample-range-growth v2.0.0-research"));
        assertTrue(text.contains("6 measured sample-range events"));
        assertTrue(text.contains("1 culture/chronology"));
        assertTrue(text.contains("DOC 0-45"));
        assertTrue(text.contains("Logistic"));
        assertTrue(text.contains("Gompertz"));
        assertTrue(text.contains("in-sample RMSE"));
        assertTrue(text.contains("not validation error or a prediction interval"));
        assertTrue(text.contains("Prediction readiness: NOT READY"));
        assertTrue(text.contains("DOC 49: no supported prediction"));
        assertFalse(text.contains("confidence interval"));
    }

    @Test public void calculatesSeparateDoc49CurveExtrapolationFromCandidateParameters() throws Exception {
        GrowthResearchDiagnostics diagnostics = parse(validProperties());

        String result = diagnostics.formatDoc49Exploration();

        assertTrue(result.contains("Low endpoint across Logistic and Gompertz: 1.18–1.19 g"));
        assertTrue(result.contains("High endpoint across Logistic and Gompertz: 1.47–1.50 g"));
        assertTrue(result.contains("mathematical extrapolation"));
        assertFalse(result.toLowerCase(Locale.US).contains("validated prediction"));
    }

    @Test public void formatsFarmerEstimateWithShortLabelsAndPreservesExperimentalRanges() throws Exception {
        GrowthResearchDiagnostics diagnostics = parse(validProperties());

        String result = diagnostics.formatDoc49FarmerEstimate();

        assertEquals("Low: 1.18–1.19 g\nHigh: 1.47–1.50 g\nDay 49", result);
    }

    @Test public void evaluatesCandidateCurvesOnlyAsExplicitDiagnostics() throws Exception {
        GrowthResearchDiagnostics diagnostics = parse(validProperties());

        assertEquals(1.185, diagnostics.logistic.valueAtDoc(49, true), 0.001);
        assertEquals(1.194, diagnostics.gompertz.valueAtDoc(49, true), 0.002);
        assertEquals(1.475, diagnostics.logistic.valueAtDoc(49, false), 0.002);
        assertEquals(1.502, diagnostics.gompertz.valueAtDoc(49, false), 0.003);
    }

    @Test public void formatsIndividualDoc49EquationsForAdvancedDetails() throws Exception {
        GrowthResearchDiagnostics diagnostics = parse(validProperties());

        String result = diagnostics.formatDoc49CandidateValues();

        assertTrue(result.contains("Endpoint | Logistic | Gompertz"));
        assertTrue(result.contains("Low | 1.184560 g | 1.193899 g"));
        assertTrue(result.contains("High | 1.474781 g | 1.501763 g"));
    }

    @Test public void checkedInAssetMatchesPinnedTrustAnchor() throws Exception {
        byte[] bytes = Files.readAllBytes(Paths.get("src", "main", "assets", "ml",
                "continuous_growth_v2_diagnostics.properties"));
        GrowthResearchDiagnostics diagnostics = GrowthResearchDiagnostics.parse(
                bytes, GrowthResearchDiagnostics.TRUSTED_DIAGNOSTICS_SHA256);
        assertFalse(diagnostics.predictionReady);
        assertTrue(diagnostics.formatForDoc(49).contains("DOC 49: no supported prediction"));
    }

    @Test public void rejectsWrongModelVersionOrDatasetFingerprint() throws Exception {
        assertRejected(validProperties().replace("model_id=prawnhub-continuous-sample-range-growth",
                "model_id=other-model"));
        assertRejected(validProperties().replace("model_version=2.0.0-research", "model_version=99"));
        assertRejected(validProperties().replace(DATASET_HASH, "0".repeat(64)));
    }

    @Test public void rejectsDigestMismatchAndMalformedOrMissingCandidateMetrics() throws Exception {
        byte[] good = validProperties().getBytes(StandardCharsets.UTF_8);
        try {
            GrowthResearchDiagnostics.parse(good, "0".repeat(64));
            fail("Expected diagnostics digest mismatch to be rejected.");
        } catch (java.io.IOException expected) {
            assertTrue(expected.getMessage().contains("hash"));
        }
        assertRejected(validProperties().replace("candidate.2.training_rmse_max_g=0.07429346923565879\n", ""));
        assertRejected(validProperties().replace("candidate.1.training_rmse_min_g=0.08601000062396259", "candidate.1.training_rmse_min_g=bad"));
    }

    @Test public void rejectsNonFiniteNegativeAndReadyMisrepresentation() throws Exception {
        assertRejected(validProperties().replace("candidate.1.training_rmse_min_g=0.08601000062396259", "candidate.1.training_rmse_min_g=NaN"));
        assertRejected(validProperties().replace("candidate.1.training_rmse_min_g=0.08601000062396259", "candidate.1.training_rmse_min_g=Infinity"));
        assertRejected(validProperties().replace("candidate.1.training_rmse_min_g=0.08601000062396259", "candidate.1.training_rmse_min_g=-1"));
        assertRejected(validProperties().replace("prediction_ready=false", "prediction_ready=true"));
    }

    private static GrowthResearchDiagnostics parse(String properties) throws Exception {
        byte[] bytes = properties.getBytes(StandardCharsets.UTF_8);
        return GrowthResearchDiagnostics.parse(bytes, sha256(bytes));
    }

    private static void assertRejected(String properties) throws Exception {
        try {
            parse(properties);
            fail("Expected invalid research diagnostics to be rejected.");
        } catch (java.io.IOException expected) {
            assertTrue(expected.getMessage() != null && !expected.getMessage().isEmpty());
        }
    }

    private static String sha256(byte[] bytes) throws Exception {
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(bytes);
        StringBuilder result = new StringBuilder();
        for (byte value : digest) result.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        return result.toString();
    }

    private static String validProperties() {
        return "schema_version=1\n"
                + "model_id=prawnhub-continuous-sample-range-growth\n"
                + "model_version=2.0.0-research\n"
                + "status=research_pipeline_no_approved_predictor\n"
                + "dataset_sha256=" + DATASET_HASH + "\n"
                + "observation_count=6\n"
                + "culture_count=1\n"
                + "observed_doc_min=0\n"
                + "observed_doc_max=45\n"
                + "prediction_ready=false\n"
                + "readiness_blocker_count=2\n"
                + "readiness_blocker.1=Need at least 5 independent cultures; found 1.\n"
                + "readiness_blocker.2=Need at least 15 genuine sample-range events; found 6.\n"
                + "candidate_count=2\n"
                + "candidate.1.name=Logistic\n"
                + "candidate.1.training_rmse_min_g=0.08601000062396259\n"
                + "candidate.1.training_rmse_max_g=0.09859851878022675\n"
                + "candidate.1.asymptote_min_g=1.2000000000000002\n"
                + "candidate.1.asymptote_max_g=1.5000000000000506\n"
                + "candidate.1.parameters_min=1.2000000000000002,0.17237300284669033,23.821225506893157\n"
                + "candidate.1.parameters_max=1.5000000000000506,0.15577786010494812,22.881612107296995\n"
                + "candidate.2.name=Gompertz\n"
                + "candidate.2.training_rmse_min_g=0.06722086312064311\n"
                + "candidate.2.training_rmse_max_g=0.07429346923565879\n"
                + "candidate.2.asymptote_min_g=1.2407315374013392\n"
                + "candidate.2.asymptote_max_g=1.5907376427364994\n"
                + "candidate.2.parameters_min=1.2407315374013392,0.11368314553432177,20.343971462611485\n"
                + "candidate.2.parameters_max=1.5907376427364994,0.09636604344992006,19.37375568478306\n";
    }
}
