package com.example.prawnhub_v2;

public class HistoryItem {
    public final String id;
    public final String timestamp;
    public final long timestampMillis;
    public final String parameter;
    public final float value;
    public final String status;
    public final String displayValue;

    public HistoryItem(String timestamp, String parameter, float value) {
        this(timestamp, parameter, value, "Important alert");
    }

    public HistoryItem(String timestamp, String parameter, float value, String status) {
        this(timestamp + ":" + parameter, timestamp, parameter, value, status);
    }

    public HistoryItem(String id, String timestamp, String parameter, float value, String status) {
        this(id, timestamp, HistoryTime.parseMillis(timestamp), parameter, value, status, null);
    }

    public HistoryItem(String id, String timestamp, long timestampMillis, String parameter, float value, String status) {
        this(id, timestamp, timestampMillis, parameter, value, status, null);
    }

    public HistoryItem(String id, String timestamp, String parameter, float value, String status, String displayValue) {
        this(id, timestamp, HistoryTime.parseMillis(timestamp), parameter, value, status, displayValue);
    }

    private HistoryItem(String id, String timestamp, long timestampMillis, String parameter, float value, String status, String displayValue) {
        this.id = id;
        this.timestamp = timestamp;
        this.timestampMillis = timestampMillis;
        this.parameter = parameter;
        this.value = value;
        this.status = status;
        this.displayValue = displayValue;
    }
}
