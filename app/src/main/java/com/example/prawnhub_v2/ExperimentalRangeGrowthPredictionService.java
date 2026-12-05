package com.example.prawnhub_v2;

import android.content.res.AssetManager;

import java.io.IOException;
import java.io.InputStream;
import java.util.Locale;

/** Verified experimental endpoint inference backed by the pinned Android model export. */
public final class ExperimentalRangeGrowthPredictionService implements GrowthPredictionService {
    static final String WARNING = "Experimental prediction — not validated for farm, feeding, or harvest decisions.";
    static final String SEMANTICS = "Predicted low/high endpoints for a representative weekly sample range; "
            + "not individual weights or actual population bounds. " + WARNING;

    private final VerifiedEndpointRangeModel model;
    private final String unavailableReason;

    public ExperimentalRangeGrowthPredictionService(AssetManager assets) {
        VerifiedEndpointRangeModel loaded = null;
        String reason = "Experimental model verification failed; no prediction is available.";
        try (InputStream manifest = assets.open("ml/endpoint_range_rf_v1.manifest.properties");
             InputStream artifact = assets.open("ml/endpoint_range_rf_v1.tsv")) {
            loaded = VerifiedEndpointRangeModel.load(manifest, artifact);
        } catch (IOException | RuntimeException error) {
            reason = "Experimental model verification failed; no prediction is available: "
                    + error.getMessage();
        }
        model = loaded;
        unavailableReason = reason;
    }

    ExperimentalRangeGrowthPredictionService(VerifiedEndpointRangeModel model) {
        this.model = model;
        this.unavailableReason = "Experimental model is unavailable; no prediction is available.";
    }

    @Override
    public PredictionResult predict(PredictionInput input) {
        if (input == null) {
            return PredictionResult.unavailable("Experimental prediction unavailable: missing DOC input.");
        }
        if (input.cultureDays < 0) {
            return PredictionResult.unavailable("Experimental prediction unavailable: DOC must be a non-negative whole number.");
        }
        if (model == null) {
            return PredictionResult.unavailable(unavailableReason);
        }
        try {
            VerifiedEndpointRangeModel.EndpointRange range = model.predict(input.cultureDays);
            float minimum = (float) range.minimumGrams;
            float maximum = (float) range.maximumGrams;
            return PredictionResult.availableRange(minimum, maximum, input.cultureDays,
                    VerifiedEndpointRangeModel.MODEL_VERSION,
                    String.format(Locale.US, "%s Model %s v%s.", SEMANTICS,
                            VerifiedEndpointRangeModel.MODEL_ID,
                            VerifiedEndpointRangeModel.MODEL_VERSION));
        } catch (IOException | RuntimeException error) {
            return PredictionResult.unavailable("Experimental prediction unavailable: " + error.getMessage());
        }
    }
}
