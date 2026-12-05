package com.example.prawnhub_v2;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

/** Device-private storage for farmer-entered measurement ranges. */
final class GrowthMeasurementStore {
    private static final String PREFS = "growth_measurements";
    private static final String RECORDS = "records";

    private GrowthMeasurementStore() { }

    static List<Measurement> load(Context context) {
        JSONArray rows;
        try {
            rows = new JSONArray(preferences(context).getString(RECORDS, "[]"));
        } catch (JSONException | RuntimeException error) {
            return Collections.emptyList();
        }
        List<Measurement> result = new ArrayList<>();
        for (int index = 0; index < rows.length(); index++) {
            JSONObject row = rows.optJSONObject(index);
            if (row == null) continue;
            int doc = row.optInt("doc", -1);
            double minimum = row.optDouble("minimum_grams", Double.NaN);
            double maximum = row.optDouble("maximum_grams", Double.NaN);
            String date = row.optString("date", "");
            String cultureId = row.optString("culture_id", "");
            if (doc < 0 || date.isEmpty() || !Double.isFinite(minimum) || minimum <= 0
                    || !Double.isFinite(maximum) || maximum < minimum) continue;
            result.add(new Measurement(doc, date, minimum, maximum, row.optInt("sample_count", 0),
                    row.optString("notes", ""), cultureId));
        }
        result.sort(Comparator.comparingInt(item -> item.doc));
        return Collections.unmodifiableList(result);
    }

    /** Appends once per DOC. Existing records are never overwritten. */
    static boolean add(Context context, Measurement measurement) {
        synchronized (GrowthMeasurementStore.class) {
            List<Measurement> existing = load(context);
            for (Measurement item : existing) if (item.doc == measurement.doc
                    && item.cultureId.equals(measurement.cultureId)) return false;
            JSONArray rows;
            try {
                rows = new JSONArray(preferences(context).getString(RECORDS, "[]"));
                JSONObject row = new JSONObject();
                row.put("doc", measurement.doc);
                row.put("date", measurement.date);
                row.put("minimum_grams", measurement.minimumGrams);
                row.put("maximum_grams", measurement.maximumGrams);
                row.put("sample_count", measurement.sampleCount);
                row.put("notes", measurement.notes);
                row.put("culture_id", measurement.cultureId);
                rows.put(row);
            } catch (JSONException | RuntimeException error) {
                return false;
            }
            return preferences(context).edit().putString(RECORDS, rows.toString()).commit();
        }
    }

    private static SharedPreferences preferences(Context context) {
        return context.getApplicationContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static final class Measurement {
        final int doc;
        final String date;
        final double minimumGrams, maximumGrams;
        final int sampleCount;
        final String notes;
        final String cultureId;

        Measurement(int doc, String date, double minimum, double maximum, int sampleCount, String notes) {
            this(doc, date, minimum, maximum, sampleCount, notes, "");
        }

        Measurement(int doc, String date, double minimum, double maximum, int sampleCount, String notes, String cultureId) {
            this.doc = doc;
            this.date = date;
            this.minimumGrams = minimum;
            this.maximumGrams = maximum;
            this.sampleCount = sampleCount;
            this.notes = notes == null ? "" : notes;
            this.cultureId = cultureId == null ? "" : cultureId;
        }

        GrowthMeasurementHistory.Event toEvent() {
            return new GrowthMeasurementHistory.Event("local-doc-" + doc, cultureId.isEmpty() ? "farm-entered" : cultureId, date, doc,
                    sampleCount, minimumGrams, maximumGrams, false);
        }
    }
}
