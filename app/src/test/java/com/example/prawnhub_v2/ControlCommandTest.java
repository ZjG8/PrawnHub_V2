package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import org.junit.Test;

public class ControlCommandTest {
    @Test public void usesTheSharedFourControlKeys() {
        assertEquals("pump1", ControlCommand.keyForControl(1));
        assertEquals("pump2", ControlCommand.keyForControl(2));
        assertEquals("pump3", ControlCommand.keyForControl(3));
        assertEquals("pump4", ControlCommand.keyForControl(4));
    }
    @Test public void rejectsLegacyOrUnknownControlKeys() {
        assertFalse(ControlCommand.isAllowedKey("filter"));
        assertFalse(ControlCommand.isAllowedKey("aerator"));
        assertTrue(ControlCommand.isAllowedKey("pump3"));
        assertTrue(ControlCommand.isAllowedKey("pump4"));
    }
    @Test(expected = IllegalArgumentException.class) public void rejectsUnknownControlNumber() { ControlCommand.keyForControl(5); }
}
