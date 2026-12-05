package com.example.prawnhub_v2;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Properties;
import java.util.Set;

/** Verified evaluator for the exported, fitted two-target endpoint Random Forest. */
public final class VerifiedEndpointRangeModel {
    public static final String MODEL_ID = "prawnhub-growth-sample-range-rf";
    public static final String MODEL_VERSION = "1";
    public static final String STATUS = "experimental_not_validated_not_for_farm_decisions";
    public static final String TRUSTED_MANIFEST_SHA256 = "ef84e8c91e529a396ab40f228a57463f8764aa9229cf9d5144e21c6e924d8309";
    public static final int MIN_DOC = 0;
    public static final int MAX_DOC = 45;
    private static final String ARTIFACT_SHA256 = "b7f0aad4f84c035440e23bf904ce7662776c99c690215d6eb40cbfce43efdcd4";
    private static final String ALGORITHM = "RandomForestRegressor with log target transform and exp inverse";
    private static final int EXPECTED_TREES = 300;
    private static final int MAX_MANIFEST_BYTES = 32 * 1024;
    private static final int MAX_MODEL_BYTES = 16 * 1024 * 1024;

    private final Tree[] minimumForest;
    private final Tree[] maximumForest;

    private VerifiedEndpointRangeModel(Tree[] minimumForest, Tree[] maximumForest) {
        this.minimumForest = minimumForest;
        this.maximumForest = maximumForest;
    }

    public static VerifiedEndpointRangeModel load(InputStream manifestStream,
                                                  InputStream artifactStream) throws IOException {
        if (manifestStream == null || artifactStream == null) {
            throw new IOException("Model manifest or artifact is missing.");
        }
        byte[] manifestBytes = readLimited(manifestStream, MAX_MANIFEST_BYTES);
        if (TRUSTED_MANIFEST_SHA256.isEmpty() || !TRUSTED_MANIFEST_SHA256.equals(sha256(manifestBytes))) {
            throw new IOException("Model manifest hash does not match the pinned identity.");
        }
        byte[] artifactBytes = readLimited(artifactStream, MAX_MODEL_BYTES);
        if (!ARTIFACT_SHA256.equals(sha256(artifactBytes))) {
            throw new IOException("Exported model artifact hash does not match the manifest.");
        }
        Properties manifest = readManifest(manifestBytes);
        validateManifest(manifest);
        return readArtifact(artifactBytes, manifest);
    }

    public EndpointRange predict(int cultureDay) throws IOException {
        if (cultureDay < MIN_DOC || cultureDay > MAX_DOC) {
            throw new IOException("DOC must be within the supported model range 0-45.");
        }
        double minimum = Math.exp(meanTreeOutput(minimumForest, cultureDay));
        double maximum = Math.exp(meanTreeOutput(maximumForest, cultureDay));
        if (!Double.isFinite(minimum) || !Double.isFinite(maximum) || minimum < 0d || maximum < 0d) {
            throw new IOException("Model produced an invalid endpoint prediction.");
        }
        if (minimum > maximum) {
            throw new IOException("Model produced reversed minimum and maximum endpoints.");
        }
        return new EndpointRange(minimum, maximum);
    }

    private static Properties readManifest(byte[] bytes) throws IOException {
        Properties manifest = new Properties();
        manifest.load(new StringReader(new String(bytes, StandardCharsets.UTF_8)));
        return manifest;
    }

    private static void validateManifest(Properties manifest) throws IOException {
        Set<String> expected = new HashSet<>(Arrays.asList(
                "schema_version", "model_id", "model_version", "model_type", "algorithm", "status",
                "target_names", "input_feature_name", "input_feature_unit", "input_feature_type", "output_unit",
                "dataset_filename", "dataset_sha256", "original_model_artifact_filename",
                "original_model_artifact_sha256", "exported_inference_artifact_filename",
                "exported_inference_artifact_sha256", "training_observation_count", "culture_count",
                "training_and_evaluation_limitations_count", "training_and_evaluation_limitation_1",
                "training_and_evaluation_limitation_2", "training_and_evaluation_limitation_3",
                "training_and_evaluation_limitation_4", "creation_date"));
        if (!manifest.stringPropertyNames().equals(expected)
                || !"1".equals(manifest.getProperty("schema_version"))
                || !MODEL_ID.equals(manifest.getProperty("model_id"))
                || !MODEL_VERSION.equals(manifest.getProperty("model_version"))
                || !STATUS.equals(manifest.getProperty("status"))
                || !"experimental_sample_range_endpoint_regressor".equals(manifest.getProperty("model_type"))
                || !ALGORITHM.equals(manifest.getProperty("algorithm"))
                || !"min_weight_g,max_weight_g".equals(manifest.getProperty("target_names"))
                || !"culture_day".equals(manifest.getProperty("input_feature_name"))
                || !"DOC days".equals(manifest.getProperty("input_feature_unit"))
                || !"whole number".equals(manifest.getProperty("input_feature_type"))
                || !"g".equals(manifest.getProperty("output_unit"))
                || !"endpoint_range_rf_v1.tsv".equals(manifest.getProperty("exported_inference_artifact_filename"))
                || !ARTIFACT_SHA256.equals(manifest.getProperty("exported_inference_artifact_sha256"))
                || !"6".equals(manifest.getProperty("training_observation_count"))
                || !"1".equals(manifest.getProperty("culture_count"))
                || !"4".equals(manifest.getProperty("training_and_evaluation_limitations_count"))) {
            throw new IOException("Model manifest identity or schema is incompatible.");
        }
        requireHash(manifest.getProperty("dataset_sha256"));
        requireHash(manifest.getProperty("original_model_artifact_sha256"));
        requireHash(manifest.getProperty("exported_inference_artifact_sha256"));
    }

    private static VerifiedEndpointRangeModel readArtifact(byte[] bytes, Properties manifest)
            throws IOException {
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(
                new java.io.ByteArrayInputStream(bytes), StandardCharsets.UTF_8))) {
            expect(reader, "PRAWNHUB_ENDPOINT_RF\t1");
            expect(reader, "MODEL\t" + MODEL_ID + "\t" + MODEL_VERSION + "\t" + STATUS + "\t" + ALGORITHM);
            expect(reader, "FEATURE\tculture_day\t0\t45");
            expect(reader, "TARGETS\tmin_weight_g\tmax_weight_g");
            expect(reader, "TRANSFORM\tnatural_log_mean_then_exp");
            expect(reader, "PROVENANCE\t6\t1\t" + manifest.getProperty("dataset_sha256")
                    + "\t" + manifest.getProperty("original_model_artifact_sha256"));
            Tree[] minimum = readForest(reader, "min_weight_g");
            Tree[] maximum = readForest(reader, "max_weight_g");
            expect(reader, "END");
            if (reader.readLine() != null) {
                throw new IOException("Exported model has unexpected trailing data.");
            }
            return new VerifiedEndpointRangeModel(minimum, maximum);
        }
    }

    private static Tree[] readForest(BufferedReader reader, String target) throws IOException {
        expect(reader, "TARGET\t" + target);
        List<Tree> trees = new ArrayList<>(EXPECTED_TREES);
        for (int index = 0; index < EXPECTED_TREES; index++) {
            expect(reader, "TREE\t" + index);
            List<Integer> features = new ArrayList<>();
            List<Integer> left = new ArrayList<>();
            List<Integer> right = new ArrayList<>();
            List<Double> thresholds = new ArrayList<>();
            List<Double> values = new ArrayList<>();
            String line;
            while ((line = reader.readLine()) != null && !"ENDTREE".equals(line)) {
                String[] fields = line.split("\t", -1);
                if (fields.length != 6 || !"NODE".equals(fields[0])) {
                    throw new IOException("Exported model node record is malformed.");
                }
                try {
                    features.add(Integer.parseInt(fields[1]));
                    thresholds.add(Double.parseDouble(fields[2]));
                    left.add(Integer.parseInt(fields[3]));
                    right.add(Integer.parseInt(fields[4]));
                    values.add(Double.parseDouble(fields[5]));
                } catch (NumberFormatException error) {
                    throw new IOException("Exported model node value is malformed.", error);
                }
            }
            if (!"ENDTREE".equals(line) || features.isEmpty()) {
                throw new IOException("Exported model tree is incomplete.");
            }
            trees.add(validateTree(features, thresholds, left, right, values));
        }
        expect(reader, "ENDTARGET");
        return trees.toArray(new Tree[0]);
    }

    private static Tree validateTree(List<Integer> features, List<Double> thresholds,
                                     List<Integer> left, List<Integer> right, List<Double> values)
            throws IOException {
        int size = features.size();
        int[] featureArray = new int[size];
        int[] leftArray = new int[size];
        int[] rightArray = new int[size];
        double[] thresholdArray = new double[size];
        double[] valueArray = new double[size];
        for (int node = 0; node < size; node++) {
            featureArray[node] = features.get(node);
            leftArray[node] = left.get(node);
            rightArray[node] = right.get(node);
            thresholdArray[node] = thresholds.get(node);
            valueArray[node] = values.get(node);
            if (!Double.isFinite(thresholdArray[node]) || !Double.isFinite(valueArray[node])) {
                throw new IOException("Exported model tree contains non-finite values.");
            }
            if (featureArray[node] == -2) {
                if (leftArray[node] != -1 || rightArray[node] != -1) {
                    throw new IOException("Exported model leaf has invalid child references.");
                }
            } else if (featureArray[node] != 0 || !validChild(leftArray[node], size)
                    || !validChild(rightArray[node], size) || leftArray[node] == rightArray[node]) {
                throw new IOException("Exported model split node is invalid.");
            }
        }
        return new Tree(featureArray, thresholdArray, leftArray, rightArray, valueArray);
    }

    private static void expect(BufferedReader reader, String expected) throws IOException {
        String actual = reader.readLine();
        if (!expected.equals(actual)) {
            throw new IOException("Exported model structure is incompatible.");
        }
    }

    private static boolean validChild(int child, int count) {
        return child >= 0 && child < count;
    }

    private static double meanTreeOutput(Tree[] forest, int cultureDay) throws IOException {
        double sum = 0d;
        for (Tree tree : forest) {
            int node = 0;
            int steps = 0;
            while (tree.feature[node] != -2) {
                if (++steps > tree.feature.length) {
                    throw new IOException("Model tree traversal did not terminate.");
                }
                node = cultureDay <= tree.threshold[node] ? tree.left[node] : tree.right[node];
            }
            sum += tree.value[node];
        }
        double mean = sum / forest.length;
        if (!Double.isFinite(mean)) {
            throw new IOException("Model produced a non-finite transformed prediction.");
        }
        return mean;
    }

    private static void requireHash(String value) throws IOException {
        if (value == null || !value.matches("[0-9a-f]{64}")) {
            throw new IOException("Model manifest contains an invalid SHA-256 value.");
        }
    }

    private static byte[] readLimited(InputStream input, int maximum) throws IOException {
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        byte[] buffer = new byte[8192];
        int count;
        while ((count = input.read(buffer)) != -1) {
            if (output.size() + count > maximum) {
                throw new IOException("Model asset exceeds the supported size limit.");
            }
            output.write(buffer, 0, count);
        }
        return output.toByteArray();
    }

    private static String sha256(byte[] data) throws IOException {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(data);
            StringBuilder result = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                result.append(String.format(java.util.Locale.ROOT, "%02x", value & 0xff));
            }
            return result.toString();
        } catch (NoSuchAlgorithmException error) {
            throw new IOException("SHA-256 is unavailable.", error);
        }
    }

    public static final class EndpointRange {
        public final double minimumGrams;
        public final double maximumGrams;

        EndpointRange(double minimumGrams, double maximumGrams) {
            this.minimumGrams = minimumGrams;
            this.maximumGrams = maximumGrams;
        }
    }

    private static final class Tree {
        final int[] feature;
        final double[] threshold;
        final int[] left;
        final int[] right;
        final double[] value;

        Tree(int[] feature, double[] threshold, int[] left, int[] right, double[] value) {
            this.feature = feature;
            this.threshold = threshold;
            this.left = left;
            this.right = right;
            this.value = value;
        }
    }
}
