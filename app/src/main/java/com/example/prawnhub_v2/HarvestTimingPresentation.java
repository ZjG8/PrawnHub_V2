package com.example.prawnhub_v2;

/** Honest UI copy while no validated harvest-timing model or outcome labels exist. */
final class HarvestTimingPresentation {
    static final String TITLE = "Harvest estimate unavailable";
    static final String DATE = "Estimated harvest date: Unavailable";
    static final String REMAINING = "Days remaining: Unavailable — no predictor is provisioned.";
    static final String EXPLANATION = "No actual verified harvest outcomes are available. Independent-culture validation is also insufficient, and no predictor artifact is provisioned. The Random Forest estimates DOC-based sample-range endpoints only; it does not predict harvest date or a farm readiness decision. A weight-threshold crossing, if separately supported in future, is not an observed harvest event.";

    private HarvestTimingPresentation() { }
}
