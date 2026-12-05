package com.example.prawnhub_v2;

/** Legacy facade for the four shared relay control keys. */
public final class PumpControlMapper {
    private PumpControlMapper() {
    }

    public static String firebaseKeyFor(int pumpNumber) {
        return ControlCommand.keyForControl(pumpNumber);
    }
}
