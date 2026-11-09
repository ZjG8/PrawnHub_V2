package com.example.prawnhub_v2;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;

import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.database.DataSnapshot;
import com.google.firebase.database.DatabaseError;
import com.google.firebase.database.FirebaseDatabase;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.ValueEventListener;

import java.util.Locale;

public class AdminDashboardActivity extends androidx.appcompat.app.AppCompatActivity {
    private TextView temperatureValue;
    private TextView salinityValue;
    private TextView waterLevelValue;
    private TextView turbidityValue;
    private TextView feedTimeValue;
    private TextView feedIntervalValue;
    private TextView midnightFeedValue;
    private DatabaseReference temperatureRef, salinityRef, waterLevelRef, turbidityRef;
    private DatabaseReference settingsRef;
    private ValueEventListener temperatureListener, salinityListener, waterLevelListener, turbidityListener;
    private ValueEventListener feedingSettingsListener;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!"admin".equalsIgnoreCase(SessionStore.getRole(this))
                || FirebaseAuth.getInstance().getCurrentUser() == null) {
            SessionStore.clear(this);
            openRoleSelection();
            return;
        }
        setContentView(R.layout.activity_admin_dashboard);

        bindViews();
        bindActions();
        DatabaseReference shrimpHubRef = FirebaseDatabase.getInstance().getReference().child("ShrimpHub");
        temperatureRef = shrimpHubRef.child("temperature");
        salinityRef = shrimpHubRef.child("tds");
        waterLevelRef = shrimpHubRef.child("waterLevel");
        turbidityRef = shrimpHubRef.child("turbidity");
        settingsRef = FirebaseDatabase.getInstance().getReference().child("settings");
    }

    @Override
    protected void onStart() {
        super.onStart();
        listenToSensorSummary();
        listenToFeedingSettings();
    }

    @Override
    protected void onStop() {
        removeSensorListeners();
        if (feedingSettingsListener != null) {
            settingsRef.removeEventListener(feedingSettingsListener);
            feedingSettingsListener = null;
        }
        super.onStop();
    }

    private void bindViews() {
        temperatureValue = findViewById(R.id.temperatureValue);
        salinityValue = findViewById(R.id.salinityValue);
        waterLevelValue = findViewById(R.id.waterLevelValue);
        turbidityValue = findViewById(R.id.turbidityValue);
        feedTimeValue = findViewById(R.id.feedTimeValue);
        feedIntervalValue = findViewById(R.id.feedIntervalValue);
        midnightFeedValue = findViewById(R.id.midnightFeedValue);
    }

    private void bindActions() {
        View reportsCard = findViewById(R.id.reportsCard);
        View settingsCard = findViewById(R.id.settingsCard);
        View historyCard = findViewById(R.id.historyCard);
        View growthCard = findViewById(R.id.growthCard);
        View manageUsersCard = findViewById(R.id.manageUsersCard);
        View logoutCard = findViewById(R.id.logoutCard);

        reportsCard.setOnClickListener(v -> startActivity(new Intent(this, ReportsActivity.class)));
        settingsCard.setOnClickListener(v -> startActivity(new Intent(this, SettingsActivity.class)));
        historyCard.setOnClickListener(v -> startActivity(new Intent(this, HistoryActivity.class)));
        growthCard.setOnClickListener(v -> startActivity(new Intent(this, GrowthActivity.class)));
        manageUsersCard.setOnClickListener(v -> startActivity(new Intent(this, ManageUsersActivity.class)));
        logoutCard.setOnClickListener(v -> logout());
    }

    private void listenToSensorSummary() {
        temperatureListener = sensorListener(value -> temperatureValue.setText(String.format(Locale.US, "%.1f C", value)));
        salinityListener = sensorListener(value -> salinityValue.setText(String.format(Locale.US, "%.0f ppt", value)));
        waterLevelListener = sensorListener(value -> waterLevelValue.setText(String.format(Locale.US, "%.1f ft", value / 30.48f)));
        turbidityListener = sensorListener(value -> turbidityValue.setText(String.format(Locale.US, "%.0f", value)));
        temperatureRef.addValueEventListener(temperatureListener);
        salinityRef.addValueEventListener(salinityListener);
        waterLevelRef.addValueEventListener(waterLevelListener);
        turbidityRef.addValueEventListener(turbidityListener);
    }

    private ValueEventListener sensorListener(ValueConsumer consumer) {
        return new ValueEventListener() {
            @Override public void onDataChange(@NonNull DataSnapshot snapshot) { consumer.accept(getFloat(snapshot, "", 0f)); }
            @Override public void onCancelled(@NonNull DatabaseError error) { }
        };
    }

    private void removeSensorListeners() {
        if (temperatureListener != null) temperatureRef.removeEventListener(temperatureListener);
        if (salinityListener != null) salinityRef.removeEventListener(salinityListener);
        if (waterLevelListener != null) waterLevelRef.removeEventListener(waterLevelListener);
        if (turbidityListener != null) turbidityRef.removeEventListener(turbidityListener);
        temperatureListener = salinityListener = waterLevelListener = turbidityListener = null;
    }

    private interface ValueConsumer { void accept(float value); }

    private void renderSensorSummary(float temperature, float salinity, float waterLevel, float turbidity) {
        temperatureValue.setText(String.format(Locale.US, "%.1f C", temperature));
        salinityValue.setText(String.format(Locale.US, "%.0f ppt", salinity));
        waterLevelValue.setText(String.format(Locale.US, "%.1f ft", waterLevel / 30.48f));
        turbidityValue.setText(String.format(Locale.US, "%.0f", turbidity));
    }

    private void listenToFeedingSettings() {
        feedingSettingsListener = new ValueEventListener() {
            @Override
            public void onDataChange(@NonNull DataSnapshot snapshot) {
                String feedTime = getString(snapshot, "feed_time", "08:00");
                int interval = Math.round(getFloat(snapshot, "feed_interval_hours", 4f));
                boolean midnightFeed = Boolean.TRUE.equals(snapshot.child("midnight_feeding").getValue(Boolean.class));

                feedTimeValue.setText("Feed Time: " + feedTime);
                feedIntervalValue.setText(String.format(Locale.US, "Feeding Interval: Every %d Hours", interval));
                midnightFeedValue.setText("Midnight Auto Feed: " + (midnightFeed ? "Enabled" : "Disabled"));
            }

            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                feedTimeValue.setText("Feed Time: Unavailable");
                feedIntervalValue.setText("Feeding Interval: Unavailable");
                midnightFeedValue.setText("Midnight Auto Feed: Unavailable");
            }
        };
        settingsRef.addValueEventListener(feedingSettingsListener);
    }

    private float getFloat(DataSnapshot snapshot, String key, float fallback) {
        Object value = key.isEmpty() ? snapshot.getValue() : snapshot.child(key).getValue();
        if (value instanceof Number) {
            return ((Number) value).floatValue();
        }
        if (value instanceof String) {
            try {
                return Float.parseFloat((String) value);
            } catch (NumberFormatException ignored) {
                return fallback;
            }
        }
        return fallback;
    }

    private String getString(DataSnapshot snapshot, String key, String fallback) {
        Object value = snapshot.child(key).getValue();
        return value == null ? fallback : String.valueOf(value);
    }

    private void logout() {
        SessionStore.clear(this);
        FirebaseAuth.getInstance().signOut();
        FirebaseDatabase.getInstance().getReference().child("auth").child("session").setValue("logged_out");
        openRoleSelection();
    }

    private void openRoleSelection() {
        Intent intent = new Intent(this, RoleSelectionActivity.class);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        startActivity(intent);
    }
}
