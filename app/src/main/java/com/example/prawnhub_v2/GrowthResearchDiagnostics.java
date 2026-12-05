package com.example.prawnhub_v2;

import android.content.res.AssetManager;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HashSet;
import java.util.Locale;
import java.util.Properties;
import java.util.Set;

/** Pinned, non-predictive Logistic/Gompertz fit diagnostics for the Growth screen. */
final class GrowthResearchDiagnostics {
    static final String ASSET_NAME = "ml/continuous_growth_v2_diagnostics.properties";
    static final String MODEL_ID = "prawnhub-continuous-sample-range-growth";
    static final String MODEL_VERSION = "2.0.0-research";
    static final String TRUSTED_DIAGNOSTICS_SHA256 = "b94bd19121eac0c9efeed2a4b839f468bed2093c332686ece0af65e2b51f2705";
    static final String TRUSTED_DATASET_SHA256 = "48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3";
    private static final int MAX_BYTES = 16 * 1024;
    private static final int MAX_BLOCKERS = 20;

    final int observationCount;
    final int cultureCount;
    final int observedDocMin;
    final int observedDocMax;
    final boolean predictionReady;
    final String[] blockers;
    final Candidate logistic;
    final Candidate gompertz;

    private GrowthResearchDiagnostics(int observationCount, int cultureCount, int observedDocMin,
                                      int observedDocMax, boolean predictionReady, String[] blockers,
                                      Candidate logistic, Candidate gompertz) {
        this.observationCount = observationCount;
        this.cultureCount = cultureCount;
        this.observedDocMin = observedDocMin;
        this.observedDocMax = observedDocMax;
        this.predictionReady = predictionReady;
        this.blockers = blockers.clone();
        this.logistic = logistic;
        this.gompertz = gompertz;
    }

    static GrowthResearchDiagnostics load(AssetManager assets) throws IOException {
        if (assets == null) throw new IOException("Asset manager is unavailable.");
        try (InputStream input = assets.open(ASSET_NAME)) {
            ByteArrayOutputStream output = new ByteArrayOutputStream();
            byte[] buffer = new byte[2048];
            int total = 0;
            int count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > MAX_BYTES) throw new IOException("Diagnostics asset exceeds its size limit.");
                output.write(buffer, 0, count);
            }
            return parse(output.toByteArray(), TRUSTED_DIAGNOSTICS_SHA256);
        }
    }

    static GrowthResearchDiagnostics parse(byte[] bytes, String trustedHash) throws IOException {
        if (bytes == null || bytes.length == 0 || bytes.length > MAX_BYTES) {
            throw new IOException("Diagnostics asset is missing or too large.");
        }
        if (trustedHash == null || !trustedHash.equals(sha256(bytes))) {
            throw new IOException("Diagnostics asset hash does not match the pinned trust anchor.");
        }
        Properties values = new Properties();
        try (InputStream input = new java.io.ByteArrayInputStream(bytes)) {
            values.load(input);
        }
        int blockerCount = integer(values, "readiness_blocker_count", 0, MAX_BLOCKERS);
        Set<String> expected = expectedKeys(blockerCount);
        if (!values.stringPropertyNames().equals(expected)) {
            throw new IOException("Diagnostics schema contains missing or unexpected fields.");
        }
        if (!"1".equals(values.getProperty("schema_version"))
                || !MODEL_ID.equals(values.getProperty("model_id"))
                || !MODEL_VERSION.equals(values.getProperty("model_version"))
                || !"research_pipeline_no_approved_predictor".equals(values.getProperty("status"))
                || !TRUSTED_DATASET_SHA256.equals(values.getProperty("dataset_sha256"))) {
            throw new IOException("Diagnostics identity or dataset fingerprint is incompatible.");
        }
        int observations = integer(values, "observation_count", 1, 100_000);
        int cultures = integer(values, "culture_count", 1, 10_000);
        int docMin = integer(values, "observed_doc_min", 0, Integer.MAX_VALUE);
        int docMax = integer(values, "observed_doc_max", docMin, Integer.MAX_VALUE);
        int candidateCount = integer(values, "candidate_count", 2, 2);
        if (candidateCount != 2 || !"false".equals(values.getProperty("prediction_ready"))
                || blockerCount == 0) {
            throw new IOException("Research diagnostics must remain explicitly not prediction-ready.");
        }
        String[] blockers = new String[blockerCount];
        for (int index = 0; index < blockerCount; index++) {
            blockers[index] = required(values, "readiness_blocker." + (index + 1));
        }
        Candidate logistic = candidate(values, 1, "Logistic");
        Candidate gompertz = candidate(values, 2, "Gompertz");
        return new GrowthResearchDiagnostics(observations, cultures, docMin, docMax, false,
                blockers, logistic, gompertz);
    }

    String formatForDoc(int actualDoc) {
        StringBuilder text = new StringBuilder();
        text.append("Continuous-growth research diagnostics (not future predictions)\n")
                .append(MODEL_ID).append(" v").append(MODEL_VERSION).append('\n')
                .append(observationCount).append(" measured sample-range events; ")
                .append(cultureCount).append(cultureCount == 1 ? " culture/chronology" : " cultures/chronologies")
                .append("; observed DOC ").append(observedDocMin).append('-').append(observedDocMax).append('\n')
                .append("Candidate fits — in-sample RMSE (not validation error or a prediction interval); ")
                .append("asymptotes are fitted parameters, not future weights:\n")
                .append(candidateText(logistic)).append('\n')
                .append(candidateText(gompertz)).append('\n')
                .append("Prediction readiness: NOT READY\n");
        for (String blocker : blockers) text.append("• ").append(blocker).append('\n');
        text.append("Supported growth prediction: unavailable; this research manifest has no approved predictor.");
        if (actualDoc > observedDocMax) {
            text.append("\nDOC ").append(actualDoc).append(": no supported prediction; outside observed DOC ")
                    .append(observedDocMin).append('-').append(observedDocMax).append(" (extrapolation withheld).");
        } else if (actualDoc >= observedDocMin) {
            text.append("\nActual DOC used: ").append(actualDoc)
                    .append(" (in observed domain; prediction still withheld by readiness gates).");
        }
        return text.toString();
    }

    String formatDoc49Exploration() {
        double logisticLow = logistic.valueAtDoc(49, true);
        double gompertzLow = gompertz.valueAtDoc(49, true);
        double logisticHigh = logistic.valueAtDoc(49, false);
        double gompertzHigh = gompertz.valueAtDoc(49, false);
        return String.format(Locale.US,
                "Low endpoint across Logistic and Gompertz: %.2f–%.2f g\n"
                        + "High endpoint across Logistic and Gompertz: %.2f–%.2f g\n"
                        + "DOC49 values are mathematical extrapolations, not supported predictions.",
                Math.min(logisticLow, gompertzLow), Math.max(logisticLow, gompertzLow),
                Math.min(logisticHigh, gompertzHigh), Math.max(logisticHigh, gompertzHigh));
    }

    String formatDoc49FarmerEstimate() {
        double logisticLow = logistic.valueAtDoc(49, true);
        double gompertzLow = gompertz.valueAtDoc(49, true);
        double logisticHigh = logistic.valueAtDoc(49, false);
        double gompertzHigh = gompertz.valueAtDoc(49, false);
        return String.format(Locale.US,
                "Low: %.2f–%.2f g\nHigh: %.2f–%.2f g\nDay 49",
                Math.min(logisticLow, gompertzLow), Math.max(logisticLow, gompertzLow),
                Math.min(logisticHigh, gompertzHigh), Math.max(logisticHigh, gompertzHigh));
    }

    String formatDoc49CandidateValues() {
        return String.format(Locale.US,
                "Endpoint | Logistic | Gompertz\nLow | %.6f g | %.6f g\nHigh | %.6f g | %.6f g",
                logistic.valueAtDoc(49, true), gompertz.valueAtDoc(49, true),
                logistic.valueAtDoc(49, false), gompertz.valueAtDoc(49, false));
    }

    private static String candidateText(Candidate candidate) {
        return String.format(Locale.US,
                "%s — in-sample RMSE min/max %.4f/%.4f g; fitted asymptote min/max %.4f/%.4f g",
                candidate.name, candidate.rmseMin, candidate.rmseMax,
                candidate.asymptoteMin, candidate.asymptoteMax);
    }

    private static Candidate candidate(Properties values, int index, String expectedName) throws IOException {
        String prefix = "candidate." + index + ".";
        String name = required(values, prefix + "name");
        if (!expectedName.equals(name)) throw new IOException("Candidate model order or identity is invalid.");
        return new Candidate(name,
                finite(values, prefix + "training_rmse_min_g", 0d, Double.MAX_VALUE),
                finite(values, prefix + "training_rmse_max_g", 0d, Double.MAX_VALUE),
                finite(values, prefix + "asymptote_min_g", Double.MIN_VALUE, Double.MAX_VALUE),
                finite(values, prefix + "asymptote_max_g", Double.MIN_VALUE, Double.MAX_VALUE),
                parameters(values, prefix + "parameters_min"),
                parameters(values, prefix + "parameters_max"));
    }

    private static double[] parameters(Properties values, String key) throws IOException {
        String[] fields = required(values, key).split(",", -1);
        if (fields.length != 3) throw new IOException("Curve parameter vector is malformed: " + key);
        double[] result = new double[3];
        try {
            for (int index = 0; index < fields.length; index++) {
                result[index] = Double.parseDouble(fields[index]);
                if (!Double.isFinite(result[index])) throw new NumberFormatException("non-finite");
            }
            if (result[0] <= 0d || result[1] <= 0d) throw new NumberFormatException("invalid curve bounds");
        } catch (NumberFormatException error) {
            throw new IOException("Curve parameter vector is invalid: " + key, error);
        }
        return result;
    }

    private static Set<String> expectedKeys(int blockerCount) {
        Set<String> keys = new HashSet<>();
        CollectionsAdd.addAll(keys, "schema_version", "model_id", "model_version", "status", "dataset_sha256",
                "observation_count", "culture_count", "observed_doc_min", "observed_doc_max",
                "prediction_ready", "readiness_blocker_count", "candidate_count");
        for (int index = 1; index <= blockerCount; index++) keys.add("readiness_blocker." + index);
        for (int index = 1; index <= 2; index++) {
            String prefix = "candidate." + index + ".";
            CollectionsAdd.addAll(keys, prefix + "name", prefix + "training_rmse_min_g",
                    prefix + "training_rmse_max_g", prefix + "asymptote_min_g", prefix + "asymptote_max_g",
                    prefix + "parameters_min", prefix + "parameters_max");
        }
        return keys;
    }

    private static String required(Properties values, String key) throws IOException {
        String value = values.getProperty(key);
        if (value == null || value.trim().isEmpty() || value.contains("\n") || value.contains("\r")) {
            throw new IOException("Diagnostics field is missing or malformed: " + key);
        }
        return value.trim();
    }

    private static int integer(Properties values, String key, int minimum, int maximum) throws IOException {
        try {
            int value = Integer.parseInt(required(values, key));
            if (value < minimum || value > maximum) throw new NumberFormatException("outside bounds");
            return value;
        } catch (NumberFormatException error) {
            throw new IOException("Diagnostics integer is invalid: " + key, error);
        }
    }

    private static double finite(Properties values, String key, double minimum, double maximum) throws IOException {
        try {
            double value = Double.parseDouble(required(values, key));
            if (!Double.isFinite(value) || value < minimum || value > maximum) {
                throw new NumberFormatException("outside finite bounds");
            }
            return value;
        } catch (NumberFormatException error) {
            throw new IOException("Diagnostics metric is invalid: " + key, error);
        }
    }

    private static String sha256(byte[] bytes) throws IOException {
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder result = new StringBuilder(64);
            for (byte value : hash) result.append(String.format(Locale.ROOT, "%02x", value & 0xff));
            return result.toString();
        } catch (NoSuchAlgorithmException error) {
            throw new IOException("SHA-256 is unavailable.", error);
        }
    }

    static final class Candidate {
        final String name;
        final double rmseMin;
        final double rmseMax;
        final double asymptoteMin;
        final double asymptoteMax;
        final double[] parametersMin;
        final double[] parametersMax;

        Candidate(String name, double rmseMin, double rmseMax,
                  double asymptoteMin, double asymptoteMax,
                  double[] parametersMin, double[] parametersMax) {
            this.name = name;
            this.rmseMin = rmseMin;
            this.rmseMax = rmseMax;
            this.asymptoteMin = asymptoteMin;
            this.asymptoteMax = asymptoteMax;
            if (Math.abs(asymptoteMin - parametersMin[0]) > 1e-12
                    || Math.abs(asymptoteMax - parametersMax[0]) > 1e-12) {
                throw new IllegalArgumentException("Curve asymptote and parameter fingerprints disagree.");
            }
            this.parametersMin = parametersMin.clone();
            this.parametersMax = parametersMax.clone();
        }

        double valueAtDoc(int doc, boolean minimumEndpoint) {
            if (doc < 0) throw new IllegalArgumentException("DOC must be non-negative.");
            double[] parameters = minimumEndpoint ? parametersMin : parametersMax;
            double exponent = Math.max(-700d, Math.min(700d, -parameters[1] * (doc - parameters[2])));
            if ("Logistic".equals(name)) return parameters[0] / (1d + Math.exp(exponent));
            double nested = Math.exp(Math.max(-700d, Math.min(700d, exponent)));
            return parameters[0] * Math.exp(-nested);
        }
    }

    private static final class CollectionsAdd {
        private CollectionsAdd() { }
        static void addAll(Set<String> values, String... items) {
            for (String item : items) values.add(item);
        }
    }
}
