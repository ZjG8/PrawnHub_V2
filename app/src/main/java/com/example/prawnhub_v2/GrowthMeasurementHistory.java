package com.example.prawnhub_v2;

import android.content.res.AssetManager;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.text.ParsePosition;
import java.text.SimpleDateFormat;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Read-only, fingerprint-checked historical sample ranges; never a mean or telemetry target. */
final class GrowthMeasurementHistory {
    static final String TRUSTED_LEGACY_DATASET_SHA256 = "3c22a5e7207a4760d8ab6fdd62040cef10a53d04bf32f0e17ab4c368e6268ce1";
    static final String LEGACY_ASSET = "ml/prawnhub_ml_training_dataset.csv";
    static final String VERIFIED_ASSET = "ml/prawnhub_verified_growth_dataset_v1.csv";
    static final String HARVEST_ASSET = "ml/farm_harvest_outcome_ledger_v1.csv";
    static final String HARVEST_CONTRACT_ASSET = "ml/prawnhub_harvest_research_contract_v1.json";

    final List<Event> events;
    final String summary;
    final String latest;
    final String harvestUnavailableReason;
    final int legacyChronologyCount;
    final int confirmedIndependentCultureCount;
    final int verifiedHarvestOutcomeCount;

    private GrowthMeasurementHistory(List<Event> events, String harvestReason, int harvestOutcomeCount) {
        this.events = Collections.unmodifiableList(new ArrayList<>(events));
        int legacyCount = 0;
        Set<String> confirmedCultures = new HashSet<>();
        for (Event event : events) {
            if (event.legacyChronology) legacyCount++;
            else confirmedCultures.add(event.cultureId);
        }
        int lowDoc = events.isEmpty() ? -1 : Integer.MAX_VALUE;
        int highDoc = events.isEmpty() ? -1 : Integer.MIN_VALUE;
        for (Event event : events) { lowDoc = Math.min(lowDoc, event.cultureDay); highDoc = Math.max(highDoc, event.cultureDay); }
        this.summary = events.isEmpty() ? "No verified sample-range events are available."
                : String.format(Locale.US,
                "%d measured sample-range events across DOC %d–%d; %d legacy chronology (culture ID unconfirmed), %d confirmed independent culture IDs.",
                events.size(), lowDoc, highDoc, legacyCount > 0 ? 1 : 0, confirmedCultures.size());
        Event last = events.isEmpty() ? null : events.get(events.size() - 1);
        this.latest = last == null ? "Latest verified sample: unavailable."
                : String.format(Locale.US, "Latest verified sample: %s (DOC %d).", last.date, last.cultureDay);
        this.harvestUnavailableReason = harvestReason;
        this.legacyChronologyCount = legacyCount > 0 ? 1 : 0;
        this.confirmedIndependentCultureCount = confirmedCultures.size();
        this.verifiedHarvestOutcomeCount = harvestOutcomeCount;
    }

    static GrowthMeasurementHistory load(AssetManager assets) throws IOException {
        if (assets == null) throw new IOException("Growth history assets are unavailable.");
        byte[] legacyBytes = readAsset(assets, LEGACY_ASSET, 64 * 1024);
        byte[] verifiedBytes = readAsset(assets, VERIFIED_ASSET, 256 * 1024);
        byte[] harvestBytes = readAsset(assets, HARVEST_ASSET, 256 * 1024);
        byte[] contractBytes = readAsset(assets, HARVEST_CONTRACT_ASSET, 64 * 1024);
        return fromVerifiedBundle(legacyBytes, verifiedBytes, harvestBytes, contractBytes);
    }

    static GrowthMeasurementHistory fromVerifiedBundle(byte[] legacyBytes, byte[] verifiedBytes,
                                                        byte[] harvestBytes, byte[] contractBytes) throws IOException {
        if (legacyBytes == null || verifiedBytes == null || harvestBytes == null || contractBytes == null
                || legacyBytes.length > 64 * 1024 || verifiedBytes.length > 256 * 1024
                || harvestBytes.length > 256 * 1024 || contractBytes.length > 64 * 1024) {
            throw new IOException("Growth source bundle is missing or exceeds its size limit.");
        }
        if (!TRUSTED_LEGACY_DATASET_SHA256.equals(sha256(legacyBytes))) {
            throw new IOException("Historical sample dataset fingerprint does not match the verified source.");
        }
        List<Event> events = parseLegacy(new String(legacyBytes, StandardCharsets.UTF_8));
        String contract = new String(contractBytes, StandardCharsets.UTF_8);
        if (jsonInteger(contract, "schema_version") != 1
                || !"prawnhub-harvest-outcome-research".equals(jsonString(contract, "model_id"))
                || !"1.0.0-research".equals(jsonString(contract, "model_version"))) {
            throw new IOException("Harvest readiness contract identity or version is incompatible.");
        }
        String contractStatus = jsonString(contract, "status");
        if (!("unavailable".equals(contractStatus) || "research_only_candidate".equals(contractStatus)
                || "eligible_for_internal_evaluation".equals(contractStatus)
                || "evaluated_on_held_out_cultures".equals(contractStatus)
                || "approved_for_experimental_app_display".equals(contractStatus))) {
            throw new IOException("Harvest readiness contract status is invalid.");
        }
        if (!TRUSTED_LEGACY_DATASET_SHA256.equals(jsonString(contract, "legacy_dataset_sha256"))
                || jsonInteger(contract, "legacy_single_chronology_event_count") != events.size()) {
            throw new IOException("Legacy growth source fingerprint or event count does not match its readiness contract.");
        }
        if (!sha256(verifiedBytes).equals(jsonString(contract, "growth_export_sha256"))) {
            throw new IOException("Verified measurement export fingerprint mismatch.");
        }
        if (!sha256(harvestBytes).equals(jsonString(contract, "harvest_ledger_sha256"))) {
            throw new IOException("Harvest outcome ledger fingerprint mismatch.");
        }
        int expectedGrowthCount = jsonInteger(contract, "verified_growth_export_event_count");
        int expectedHarvestCount = jsonInteger(contract, "harvest_outcome_count");
        List<Event> verified = parseVerified(new String(verifiedBytes, StandardCharsets.UTF_8));
        int actualHarvestCount = countCsvRows(new String(harvestBytes, StandardCharsets.UTF_8));
        if (verified.size() != expectedGrowthCount || actualHarvestCount != expectedHarvestCount) {
            throw new IOException("Growth or harvest record count does not match its readiness contract.");
        }
        if (jsonBoolean(contract, "prediction_ready") || jsonBoolean(contract, "artifact_provisioned")
                || !"null".equals(jsonScalar(contract, "artifact_sha256"))) {
            throw new IOException("No harvest predictor is approved for this Growth screen build.");
        }
        events.addAll(verified);
        events.sort(Comparator.comparing((Event event) -> event.date)
                .thenComparing(event -> event.samplingEventId));
        String reason = expectedHarvestCount == 0
                ? "Harvest estimate unavailable: no actual verified harvest outcomes are available; independent-culture validation is also insufficient and no predictor artifact is provisioned."
                : "Harvest estimate unavailable: actual outcomes are recorded, but no independently evaluated and approved predictor artifact is provisioned.";
        return new GrowthMeasurementHistory(events, reason, expectedHarvestCount);
    }

    static List<Event> parseLegacy(String text) throws IOException {
        List<List<String>> rows = parseCsv(text);
        List<String> header = list("sampling_date_ph", "culture_day", "sample_size_prawns", "minWeightG",
                "maxWeightG", "reported_range", "weight_target_provenance", "weight_target_semantics");
        if (rows.isEmpty() || !rows.get(0).equals(header)) throw new IOException("Legacy growth dataset schema is invalid.");
        List<Event> events = new ArrayList<>();
        Set<Integer> days = new HashSet<>();
        for (int i = 1; i < rows.size(); i++) {
            List<String> row = rows.get(i);
            if (row.size() != header.size()) throw new IOException("Legacy growth event is malformed.");
            try {
                int doc = Integer.parseInt(row.get(1));
                int sampleSize = Integer.parseInt(row.get(2));
                parseDate(row.get(0));
                if (doc < 0 || sampleSize < 1 || !days.add(doc)
                        || !"farm_manual_representative_sample_range".equals(row.get(6))
                        || !"observed_low_high_range_of_five_representative_prawns_not_mean".equals(row.get(7))) {
                    throw new IOException("Legacy measurement identity or semantics are invalid.");
                }
                double minimum = finitePositive(row.get(3));
                double maximum = finitePositive(row.get(4));
                if (minimum > maximum) throw new IOException("Legacy sample range endpoints are reversed.");
                events.add(new Event("legacy-doc-" + doc, "", row.get(0), doc,
                        sampleSize, minimum, maximum, true));
            } catch (NumberFormatException error) {
                throw new IOException("Legacy growth event contains an invalid date or number.", error);
            }
        }
        if (events.size() != 7) throw new IOException("Expected the seven fingerprinted legacy observations.");
        events.sort(Comparator.comparingInt(event -> event.cultureDay));
        return events;
    }

    static List<Event> parseVerified(String text) throws IOException {
        List<List<String>> rows = parseCsv(text);
        List<String> header = list("sampling_event_id", "culture_id", "culture_start_date_ph", "sampling_date_ph",
                "culture_day", "sample_size_prawns", "min_weight_g", "max_weight_g", "mean_weight_g",
                "weight_target_semantics", "weight_target_provenance", "source_reference", "verified_by");
        if (rows.isEmpty() || !rows.get(0).equals(header)) throw new IOException("Verified growth export schema is invalid.");
        List<Event> events = new ArrayList<>();
        Set<String> ids = new HashSet<>();
        Set<String> cultureDays = new HashSet<>();
        for (int i = 1; i < rows.size(); i++) {
            List<String> row = rows.get(i);
            if (row.size() != header.size()) throw new IOException("Verified growth event is malformed.");
            try {
                String eventId = row.get(0);
                String cultureId = row.get(1);
                long startDay = parseDate(row.get(2));
                long sampledDay = parseDate(row.get(3));
                int doc = Integer.parseInt(row.get(4));
                int size = row.get(5).isEmpty() ? 0 : Integer.parseInt(row.get(5));
                double minimum = finitePositive(row.get(6));
                double maximum = finitePositive(row.get(7));
                if (eventId.isEmpty() || cultureId.isEmpty() || !ids.add(eventId)
                        || !cultureDays.add(cultureId + "\0" + doc) || doc < 0 || size < 0
                        || sampledDay < startDay || sampledDay - startDay != doc
                        || minimum > maximum
                        || !("sample_range_endpoints".equals(row.get(9))
                        || "documented_mean_and_sample_range".equals(row.get(9)))
                        || !row.get(10).startsWith("farm_") || row.get(11).isEmpty() || row.get(12).isEmpty()) {
                    throw new IOException("Verified event identity, dates, provenance, or range semantics are invalid.");
                }
                if (!row.get(8).isEmpty()) finitePositive(row.get(8));
                if (!row.get(8).isEmpty() && !"documented_mean_and_sample_range".equals(row.get(9))) {
                    throw new IOException("A mean requires documented measured-mean semantics.");
                }
                boolean unconfirmedChronology = "legacy-prawnhub-chronology-unconfirmed".equals(cultureId);
                events.add(new Event(eventId, cultureId, row.get(3), doc, size, minimum, maximum, unconfirmedChronology));
            } catch (NumberFormatException error) {
                throw new IOException("Verified growth event contains an invalid date or number.", error);
            }
        }
        return events;
    }

    String formatHistory() {
        return formatEvents(events);
    }

    static String formatEvents(List<Event> events) {
        StringBuilder output = new StringBuilder();
        output.append("Observed sample ranges — low/high endpoints among sampled prawns; not means, confidence intervals, or individual records.\n");
        for (Event event : events) {
            String sampleSize = event.sampleSize > 0 ? String.format(Locale.US, "n=%d · ", event.sampleSize) : "";
            output.append(String.format(Locale.US, "DOC %d · %s · %s%s · range midpoint %s (derived, not an individual measurement)\n", event.cultureDay,
                    event.date, sampleSize, formatRange(event), formatMidpoint(event)));
        }
        return output.toString().trim();
    }

    static String formatRange(Event event) {
        if (event.maximumGrams < 0.5d) {
            return decimal(event.minimumGrams * 1000d) + "–" + decimal(event.maximumGrams * 1000d) + " mg";
        }
        return decimal(event.minimumGrams) + "–" + decimal(event.maximumGrams) + " g";
    }

    static String formatMidpoint(Event event) {
        double midpoint = (event.minimumGrams + event.maximumGrams) / 2d;
        if (event.maximumGrams < 0.5d) return decimal(midpoint * 1000d) + " mg";
        return decimal(midpoint) + " g";
    }

    private static String decimal(double value) {
        String formatted = String.format(Locale.US, "%.4f", value);
        int end = formatted.length();
        while (end > 0 && formatted.charAt(end - 1) == '0') end--;
        if (end > 0 && formatted.charAt(end - 1) == '.') end--;
        return formatted.substring(0, end);
    }

    private static double finitePositive(String text) throws IOException {
        try {
            double value = Double.parseDouble(text);
            if (!Double.isFinite(value) || value <= 0d) throw new NumberFormatException();
            return value;
        } catch (NumberFormatException error) {
            throw new IOException("Weight endpoints must be positive finite values.", error);
        }
    }

    private static int countCsvRows(String text) throws IOException {
        List<List<String>> rows = parseCsv(text);
        return Math.max(0, rows.size() - 1);
    }

    private static long parseDate(String value) throws IOException {
        SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
        format.setLenient(false);
        format.setTimeZone(java.util.TimeZone.getTimeZone("UTC"));
        ParsePosition position = new ParsePosition(0);
        java.util.Date parsed = format.parse(value, position);
        if (parsed == null || position.getIndex() != value.length()) throw new IOException("Date must be a real ISO YYYY-MM-DD value.");
        return Math.floorDiv(parsed.getTime(), 86_400_000L);
    }

    private static List<List<String>> parseCsv(String text) throws IOException {
        List<List<String>> rows = new ArrayList<>();
        List<String> row = new ArrayList<>();
        StringBuilder field = new StringBuilder();
        boolean quoted = false;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (quoted) {
                if (c == '"' && i + 1 < text.length() && text.charAt(i + 1) == '"') {
                    field.append('"'); i++;
                } else if (c == '"') quoted = false;
                else field.append(c);
            } else if (c == '"' && field.length() == 0) quoted = true;
            else if (c == ',') { row.add(field.toString()); field.setLength(0); }
            else if (c == '\n' || c == '\r') {
                if (c == '\r' && i + 1 < text.length() && text.charAt(i + 1) == '\n') i++;
                row.add(field.toString()); field.setLength(0);
                if (!(row.size() == 1 && row.get(0).isEmpty())) rows.add(row);
                row = new ArrayList<>();
            } else field.append(c);
        }
        if (quoted) throw new IOException("CSV contains an unterminated quoted field.");
        if (field.length() > 0 || !row.isEmpty()) { row.add(field.toString()); rows.add(row); }
        return rows;
    }

    private static byte[] readAsset(AssetManager assets, String path, int limit) throws IOException {
        try (InputStream input = assets.open(path); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[2048];
            int total = 0, count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > limit) throw new IOException("Growth history asset exceeds its size limit.");
                output.write(buffer, 0, count);
            }
            return output.toByteArray();
        }
    }

    private static String jsonString(String json, String key) throws IOException {
        String value = jsonScalar(json, key);
        if (!value.startsWith("\"") || !value.endsWith("\"")) throw new IOException("Harvest contract field is invalid: " + key);
        return value.substring(1, value.length() - 1);
    }

    private static String jsonScalar(String json, String key) throws IOException {
        Matcher matcher = Pattern.compile("\\\"" + Pattern.quote(key) + "\\\"\\s*:\\s*(\\\"(?:[^\\\"\\\\]|\\\\.)*\\\"|null|true|false|-?[0-9]+)").matcher(json);
        if (!matcher.find()) throw new IOException("Harvest contract field is missing: " + key);
        return matcher.group(1);
    }

    private static int jsonInteger(String json, String key) throws IOException {
        try { return Integer.parseInt(jsonScalar(json, key)); }
        catch (NumberFormatException error) { throw new IOException("Harvest contract count is invalid: " + key, error); }
    }

    private static boolean jsonBoolean(String json, String key) throws IOException {
        String value = jsonScalar(json, key);
        if (!"true".equals(value) && !"false".equals(value)) throw new IOException("Harvest contract flag is invalid: " + key);
        return Boolean.parseBoolean(value);
    }

    private static String sha256(byte[] bytes) throws IOException {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder result = new StringBuilder(64);
            for (byte item : digest) result.append(String.format(Locale.ROOT, "%02x", item & 0xff));
            return result.toString();
        } catch (NoSuchAlgorithmException error) { throw new IOException("SHA-256 is unavailable.", error); }
    }

    private static List<String> list(String... values) {
        List<String> result = new ArrayList<>();
        Collections.addAll(result, values);
        return result;
    }

    static final class Event {
        final String samplingEventId, cultureId, date;
        final int cultureDay, sampleSize;
        final double minimumGrams, maximumGrams;
        final boolean legacyChronology;

        Event(String eventId, String cultureId, String date, int doc, int size,
              double minimum, double maximum, boolean legacy) {
            this.samplingEventId = eventId; this.cultureId = cultureId; this.date = date;
            this.cultureDay = doc; this.sampleSize = size; this.minimumGrams = minimum;
            this.maximumGrams = maximum; this.legacyChronology = legacy;
        }
    }
}
