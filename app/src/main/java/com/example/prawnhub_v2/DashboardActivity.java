package com.example.prawnhub_v2;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.widget.Button;
import android.widget.CompoundButton;
import android.widget.LinearLayout;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import com.google.firebase.database.DataSnapshot;
import com.google.firebase.database.DatabaseError;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;
import com.google.firebase.database.Query;
import com.google.firebase.database.ValueEventListener;
import java.text.DateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Farmer dashboard: sensor monitoring and deliberately manual system controls. */
public class DashboardActivity extends BaseNavActivity {
    private static final String ML_TAG="PrawnHubML";
    private DatabaseReference database, controlRef, feederRef, temperatureRef, tdsRef, turbidityRef, waterLevelRef;
    private Query forecastHistoryQuery;
    private TextView pondStatusText, tempText, tempStatusText, salText, salStatusText, turbText, turbStatusText, waterText, waterStatusText, userSummaryText, settingsPreviewText, forecastStatusText, forecastValuesText, forecastTimeText;
    private LinearLayout adminSection, tempCard, salCard, turbCard, waterCard;
    private Switch pump1Switch, pump2Switch, pump3Switch, pump4Switch;
    private TextView feedStatusText, lastFeedText, feedAmountText, feedCountText;
    private Button feedNowButton;
    private float minTemp = 28, maxTemp = 32, minSal = 15, maxSal = 25, minTurb = 0, maxTurb = 45, overflowLimit = 5;
    private boolean updating, feederRunning;
    private Runnable feedCommandTimeout;
    private SensorAlertDebouncer.State temperatureAlertState = SensorAlertDebouncer.State.initial();
    private SensorAlertDebouncer.State salinityAlertState = SensorAlertDebouncer.State.initial();
    private SensorAlertDebouncer.State turbidityAlertState = SensorAlertDebouncer.State.initial();
    private SensorAlertDebouncer.State waterAlertState = SensorAlertDebouncer.State.initial();
    private ValueEventListener settingsListener, temperatureListener, tdsListener, turbidityListener, waterLevelListener, controlsListener, feederListener, adminListener, forecastListener;
    private SensorForecastModel forecastModel;
    private boolean listenersAttached;
    private final ExecutorService mlExecutor=Executors.newSingleThreadExecutor();
    private final Handler mainHandler=new Handler(Looper.getMainLooper());
    private long forecastRequest;
    private Float liveTemperature, liveTds, liveTurbidity, liveWaterLevel;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state); setContentView(R.layout.activity_dashboard); setupBottomNav();
        database = FirebaseDatabase.getInstance().getReference(); controlRef = database.child("ShrimpHub").child("control"); feederRef=database.child("ShrimpHub").child("feeder"); temperatureRef=database.child("ShrimpHub").child("temperature"); tdsRef=database.child("ShrimpHub").child("tds"); turbidityRef=database.child("ShrimpHub").child("turbidity"); waterLevelRef=database.child("ShrimpHub").child("waterLevel"); forecastHistoryQuery=database.child("ShrimpHub").child("history").orderByChild("timestamp").limitToLast(80); bind(); loadForecastModel();
        adminSection.setVisibility("admin".equalsIgnoreCase(SessionStore.getRole(this)) ? android.view.View.VISIBLE : android.view.View.GONE);
        requestNotifications(); bindControls();
    }
    @Override protected void onStart() { super.onStart(); attachListeners(); }
    @Override protected void onStop() { forecastRequest++; detachListeners(); super.onStop(); }
    @Override protected void onDestroy() { forecastRequest++; if(feedCommandTimeout!=null)mainHandler.removeCallbacks(feedCommandTimeout); mlExecutor.shutdownNow(); super.onDestroy(); }
    private void loadForecastModel() { forecastStatusText.setText("Loading offline forecast model..."); mlExecutor.execute(()-> { SensorForecastModel loaded=SensorForecastModel.load(getApplicationContext()); mainHandler.post(()-> { if(isFinishing()||isDestroyed()) return; forecastModel=loaded; if(loaded==null) { forecastStatusText.setText("Forecast unavailable: model could not be loaded."); forecastValuesText.setText(""); forecastTimeText.setText(""); } else { forecastStatusText.setText("Forecast model loaded. Waiting for recent readings."); Log.i(ML_TAG,"Model load completed without blocking the dashboard."); if(listenersAttached){forecastHistoryQuery.removeEventListener(forecastListener);listenForecast();} } }); }); }
    private void attachListeners() { if (listenersAttached) return; listenersAttached=true; listenSettings(); listenSensors(); listenControls(); listenFeeder(); listenForecast(); listenAdmin(); }
    private void detachListeners() { if (!listenersAttached) return; database.child("settings").removeEventListener(settingsListener); temperatureRef.removeEventListener(temperatureListener); tdsRef.removeEventListener(tdsListener); turbidityRef.removeEventListener(turbidityListener); waterLevelRef.removeEventListener(waterLevelListener); controlRef.removeEventListener(controlsListener); feederRef.removeEventListener(feederListener); forecastHistoryQuery.removeEventListener(forecastListener); if (adminListener != null) database.child("users").removeEventListener(adminListener); listenersAttached=false; }
    private void bind() {
        pondStatusText=f(R.id.pondStatusText); tempText=f(R.id.tempText); tempStatusText=f(R.id.tempStatusText); salText=f(R.id.salText); salStatusText=f(R.id.salStatusText); turbText=f(R.id.turbText); turbStatusText=f(R.id.turbStatusText); waterText=f(R.id.waterText); waterStatusText=f(R.id.waterStatusText); userSummaryText=f(R.id.userSummaryText); settingsPreviewText=f(R.id.settingsPreviewText); forecastStatusText=f(R.id.forecastStatusText); forecastValuesText=f(R.id.forecastValuesText); forecastTimeText=f(R.id.forecastTimeText);
        adminSection=findViewById(R.id.adminSection); tempCard=findViewById(R.id.tempCard); salCard=findViewById(R.id.salCard); turbCard=findViewById(R.id.turbCard); waterCard=findViewById(R.id.waterCard); pump1Switch=findViewById(R.id.pump1Switch); pump2Switch=findViewById(R.id.pump2Switch); pump3Switch=findViewById(R.id.pump3Switch); pump4Switch=findViewById(R.id.pump4Switch); feedStatusText=f(R.id.feedStatusText); lastFeedText=f(R.id.lastFeedText); feedAmountText=f(R.id.feedAmountText); feedCountText=f(R.id.feedCountText); feedNowButton=findViewById(R.id.feedNowButton);
    }
    private TextView f(int id) { return findViewById(id); }
    private void bindControls() {
        CompoundButton.OnCheckedChangeListener listener=(v,on)-> { if (!updating) controlRef.child(pumpKeyFor(v.getId())).setValue(on).addOnFailureListener(e->Toast.makeText(this,"Control update failed.",Toast.LENGTH_SHORT).show()); };
        pump1Switch.setOnCheckedChangeListener(listener); pump2Switch.setOnCheckedChangeListener(listener); pump3Switch.setOnCheckedChangeListener(listener); pump4Switch.setOnCheckedChangeListener(listener);
        feedNowButton.setOnClickListener(v -> requestManualFeed());
        ((Button)findViewById(R.id.manageUsersButton)).setOnClickListener(v->startActivity(new Intent(this,ManageUsersActivity.class)));
        ((Button)findViewById(R.id.exportReportButton)).setOnClickListener(v->startActivity(new Intent(this,ReportsActivity.class)));
    }
    private String pumpKeyFor(int switchId) {
        if (switchId == R.id.pump1Switch) return PumpControlMapper.firebaseKeyFor(1);
        if (switchId == R.id.pump2Switch) return PumpControlMapper.firebaseKeyFor(2);
        if (switchId == R.id.pump3Switch) return PumpControlMapper.firebaseKeyFor(3);
        if (switchId == R.id.pump4Switch) return PumpControlMapper.firebaseKeyFor(4);
        throw new IllegalArgumentException("Unsupported pump switch: " + switchId);
    }
    private void requestManualFeed() { if(feederRunning) return; feedNowButton.setEnabled(false); feedStatusText.setText("Status: Request sent"); feederRef.child("feedNow").setValue(true).addOnSuccessListener(unused->{ feedStatusText.setText("Status: Waiting for ESP32"); scheduleFeedCommandTimeout(); }).addOnFailureListener(error->{ feedStatusText.setText("Status: Request failed"); feedNowButton.setEnabled(true); Log.w(ML_TAG,"Manual feed request write failed",error); Toast.makeText(this,"Feed request failed: "+error.getMessage(),Toast.LENGTH_LONG).show(); }); }
    private void scheduleFeedCommandTimeout() { if(feedCommandTimeout!=null)mainHandler.removeCallbacks(feedCommandTimeout); feedCommandTimeout=()->{ if(!feederRunning) feedStatusText.setText("Status: Timed out waiting for ESP32"); }; mainHandler.postDelayed(feedCommandTimeout,30_000L); }
    private void listenSettings() { settingsListener = new ValueEventListener() {
        @Override public void onDataChange(@NonNull DataSnapshot s) { minTemp=n(s,"min_temp",28); maxTemp=n(s,"max_temp",32); minSal=n(s,"min_sal",15); maxSal=n(s,"max_sal",25); minTurb=n(s,"min_turb",0); maxTurb=n(s,"max_turb",45); overflowLimit=n(s,"overflow_limit",5); NotificationSettings.syncFromSettings(DashboardActivity.this,s); settingsPreviewText.setText(String.format(Locale.US,"Temp %.1f–%.1f C | Salinity %.0f–%.0f ppt | Turbidity %.1f–%.1f",minTemp,maxTemp,minSal,maxSal,minTurb,maxTurb)); }
        @Override public void onCancelled(@NonNull DatabaseError e) { Toast.makeText(DashboardActivity.this,"Settings unavailable.",Toast.LENGTH_SHORT).show(); }
    }; database.child("settings").addValueEventListener(settingsListener); }
    /** Leaf listeners deliberately avoid /ShrimpHub because that parent contains unbounded history. */
    private void listenSensors() { Log.i(ML_TAG,"Listening to four live sensor leaves; no /ShrimpHub parent listener."); temperatureListener=liveListener("/ShrimpHub/temperature",value->{liveTemperature=value;renderLiveSensors();}); tdsListener=liveListener("/ShrimpHub/tds",value->{liveTds=value;renderLiveSensors();}); turbidityListener=liveListener("/ShrimpHub/turbidity",value->{liveTurbidity=value;renderLiveSensors();}); waterLevelListener=liveListener("/ShrimpHub/waterLevel",value->{liveWaterLevel=value;renderLiveSensors();}); temperatureRef.addValueEventListener(temperatureListener); tdsRef.addValueEventListener(tdsListener); turbidityRef.addValueEventListener(turbidityListener); waterLevelRef.addValueEventListener(waterLevelListener); }
    private interface SensorValue { void update(Float value); }
    private ValueEventListener liveListener(String path, SensorValue callback) { return new ValueEventListener() { @Override public void onDataChange(@NonNull DataSnapshot snapshot) { callback.update(number(snapshot.getValue())); } @Override public void onCancelled(@NonNull DatabaseError error) { Log.w(ML_TAG,"Live sensor listener cancelled: "+path,error.toException()); Toast.makeText(DashboardActivity.this,"Live sensor data unavailable.",Toast.LENGTH_SHORT).show(); } }; }
    private void renderLiveSensors() { if(liveTemperature==null||liveTds==null||liveTurbidity==null||liveWaterLevel==null)return; render(liveTemperature,liveTds,liveTurbidity,liveWaterLevel); }
    private void render(float temp,float salinity,float turb,float waterCm) {
        tempText.setText(String.format(Locale.US,"%.1f C",temp)); salText.setText(String.format(Locale.US,"%.1f ppt",salinity)); turbText.setText(String.format(Locale.US,"%.1f",turb)); float waterFt=waterCm/30.48f; waterText.setText(String.format(Locale.US,"%.1f ft",waterFt));
        PondConditionEvaluator.Result conditions=PondConditionEvaluator.evaluate(temp,salinity,turb,waterCm,minTemp,maxTemp,minSal,maxSal,minTurb,maxTurb,overflowLimit); boolean t=conditions.temperature!=PondConditionEvaluator.Status.NORMAL, s=conditions.tds!=PondConditionEvaluator.Status.NORMAL, u=conditions.turbidity!=PondConditionEvaluator.Status.NORMAL, w=conditions.water!=PondConditionEvaluator.Status.NORMAL; card(tempCard,tempStatusText,conditionLabel(conditions.temperature,"Stable"),t,R.color.alert_red); card(salCard,salStatusText,conditionLabel(conditions.tds,"Normal"),s,R.color.alert_yellow); card(turbCard,turbStatusText,conditionLabel(conditions.turbidity,"Normal"),u,R.color.alert_red); card(waterCard,waterStatusText,conditionLabel(conditions.water,"Normal"),w,R.color.alert_yellow);
        int issues=(t?1:0)+(s?1:0)+(u?1:0)+(w?1:0); pondStatusText.setText(issues==0?"Healthy":issues<3?"Monitor conditions":"Action needed"); pondStatusText.setTextColor(ContextCompat.getColor(this,issues==0?R.color.status_green:issues<3?R.color.alert_yellow:R.color.alert_red));
        temperatureAlertState = notifyAfterConfirmation(temperatureAlertState, t, "Temperature is outside the safe range.", 1003);
        salinityAlertState = notifyAfterConfirmation(salinityAlertState, s, "Salinity is outside the configured ppt range.", 1004);
        turbidityAlertState = notifyAfterConfirmation(turbidityAlertState, u, "Turbidity is outside the configured range.", 1005);
        waterAlertState = notifyAfterConfirmation(waterAlertState, w, "Water level is outside the safe range.", 1002);
    }
    private SensorAlertDebouncer.State notifyAfterConfirmation(SensorAlertDebouncer.State state, boolean outOfRange, String message, int notificationId) { SensorAlertDebouncer.Decision decision=SensorAlertDebouncer.evaluate(state,outOfRange,2); if(decision.shouldAlert) NotificationHelper.showAlert(this,"PrawnHub Alert",message,notificationId); return decision.state; }
    private void card(LinearLayout c,TextView label,String text,boolean bad,int color) { c.setBackgroundResource(bad?R.drawable.card_alert:R.drawable.card_background); label.setText(text); label.setTextColor(ContextCompat.getColor(this,bad?color:R.color.status_green)); }
    private String conditionLabel(PondConditionEvaluator.Status status,String normal) { return status==PondConditionEvaluator.Status.NORMAL?normal:status==PondConditionEvaluator.Status.CRITICAL?"Critical":status==PondConditionEvaluator.Status.WARNING?"Warning":"Unavailable"; }
    private void listenForecast() { forecastListener=new ValueEventListener() {
        @Override public void onDataChange(@NonNull DataSnapshot snapshot) { Log.i(ML_TAG,"Loaded "+snapshot.getChildrenCount()+" records from /ShrimpHub/history (limitToLast=80)."); renderForecast(snapshot); }
        @Override public void onCancelled(@NonNull DatabaseError error) { forecastStatusText.setText("Forecast unavailable: recent history could not be read."); forecastValuesText.setText(""); forecastTimeText.setText(""); }
    }; forecastHistoryQuery.addValueEventListener(forecastListener); }
    private void renderForecast(DataSnapshot snapshot) {
        SensorForecastModel model=forecastModel;
        if(model==null) { forecastStatusText.setText("Loading offline forecast model..."); forecastValuesText.setText(""); forecastTimeText.setText(""); return; }
        Map<Long,Float[]> grouped=new HashMap<>();
        for(DataSnapshot row:snapshot.getChildren()) { String marker=String.valueOf(row.child("dataStatus").getValue()).toLowerCase(Locale.US); if(marker.contains("simulated")||marker.contains("reconstruction")) continue; long time=HistoryTime.parseMillis(String.valueOf(row.child("timestamp").getValue())); if(time==0) continue; Float[] values=grouped.containsKey(time)?grouped.get(time):new Float[4]; values[0]=forecastNumber(row,"temperature",values[0]); values[1]=forecastNumber(row,"tds",values[1]); values[2]=forecastNumber(row,"turbidity",values[2]); values[3]=forecastNumber(row,"waterLevel",values[3]); Float recorded=forecastNumber(row,"rec_val",null); String type=String.valueOf(row.child("param_type").getValue()).toLowerCase(Locale.US); if(recorded!=null) { if(type.equals("temp")||type.equals("temperature")) values[0]=recorded; else if(type.equals("tds")||type.equals("salinity")) values[1]=recorded; else if(type.equals("turbidity")) values[2]=recorded; else if(type.equals("water_level")||type.equals("waterlevel")) values[3]=recorded; } grouped.put(time,values); }
        List<SensorForecastModel.Reading> readings=new ArrayList<>(); for(Map.Entry<Long,Float[]> entry:grouped.entrySet()) { Float[] v=entry.getValue(); readings.add(new SensorForecastModel.Reading(entry.getKey(),v[0],v[1],v[2],v[3])); } readings.sort(Comparator.comparingLong(value->value.timestamp)); long request=++forecastRequest; forecastStatusText.setText("Calculating one-hour forecast..."); mlExecutor.execute(()-> { SensorForecastModel.Result result=model.predict(readings); mainHandler.post(()-> { if(isFinishing()||isDestroyed()||request!=forecastRequest) return; forecastStatusText.setText(result.status); if(!result.available) { forecastValuesText.setText(""); forecastTimeText.setText(""); return; } forecastValuesText.setText(formatForecast(result.values)); forecastTimeText.setText("Prediction time: "+DateFormat.getDateTimeInstance(DateFormat.SHORT,DateFormat.SHORT).format(result.predictionTime)); }); });
    }
    private String formatForecast(Map<String,Float> values) { return ForecastDisplayFormatter.format(values); }
    private Float forecastNumber(DataSnapshot row,String key,Float fallback) { return number(row.child(key).getValue(),fallback); }
    private Float number(Object value) { return number(value,null); }
    private Float number(Object value,Float fallback) { return ForecastValueParser.parse(value,fallback); }
    private void listenControls() { controlsListener = new ValueEventListener() { @Override public void onDataChange(@NonNull DataSnapshot s) { updating=true; try { pump1Switch.setChecked(Boolean.TRUE.equals(s.child(PumpControlMapper.firebaseKeyFor(1)).getValue(Boolean.class))); pump2Switch.setChecked(Boolean.TRUE.equals(s.child(PumpControlMapper.firebaseKeyFor(2)).getValue(Boolean.class))); pump3Switch.setChecked(Boolean.TRUE.equals(s.child(PumpControlMapper.firebaseKeyFor(3)).getValue(Boolean.class))); pump4Switch.setChecked(Boolean.TRUE.equals(s.child(PumpControlMapper.firebaseKeyFor(4)).getValue(Boolean.class))); } finally { updating=false; } } @Override public void onCancelled(@NonNull DatabaseError e) { updating=false; } }; controlRef.addValueEventListener(controlsListener); }
    private void listenFeeder() { feederListener = new ValueEventListener() { @Override public void onDataChange(@NonNull DataSnapshot s) { feederRunning=Boolean.TRUE.equals(s.child("feeding").getValue(Boolean.class)); boolean feedNow=Boolean.TRUE.equals(s.child("feedNow").getValue(Boolean.class)); String commandStatus=String.valueOf(s.child("commandStatus").getValue()==null?"":s.child("commandStatus").getValue()).toLowerCase(Locale.US); String status=FeederCommandUiState.message(commandStatus,feedNow,feederRunning); feedStatusText.setText(status); if(feedCommandTimeout!=null && ("accepted".equals(commandStatus)||"feeding".equals(commandStatus)||"completed".equals(commandStatus)||"failed".equals(commandStatus)))mainHandler.removeCallbacks(feedCommandTimeout); lastFeedText.setText("Last feed: "+String.valueOf(s.child("lastFeedTime").getValue()==null?"--":s.child("lastFeedTime").getValue())); feedAmountText.setText(String.format(Locale.US,"Feed amount: %.0f g",n(s,"feedAmount",0))); feedCountText.setText(String.format(Locale.US,"Feed count: %.0f",n(s,"feedCount",0))); feedNowButton.setEnabled(!feederRunning&&!feedNow); } @Override public void onCancelled(@NonNull DatabaseError e) { Log.w(ML_TAG,"Feeder listener cancelled",e.toException()); feedStatusText.setText("Status: Unavailable"); feedNowButton.setEnabled(false); } }; feederRef.addValueEventListener(feederListener); }
    private void listenAdmin() { if(!"admin".equalsIgnoreCase(SessionStore.getRole(this))) return; adminListener = new ValueEventListener() { @Override public void onDataChange(@NonNull DataSnapshot s) { userSummaryText.setText(String.format(Locale.US,"%d registered users",s.getChildrenCount())); } @Override public void onCancelled(@NonNull DatabaseError e) { userSummaryText.setText("User summary unavailable"); } }; database.child("users").addValueEventListener(adminListener); }
    private float n(DataSnapshot s,String key,float fallback) { Object v=s.child(key).getValue(); if(v instanceof Number)return ((Number)v).floatValue(); try{return v==null?fallback:Float.parseFloat(String.valueOf(v));}catch(NumberFormatException e){return fallback;} }
    private void requestNotifications() { if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.TIRAMISU&&ContextCompat.checkSelfPermission(this,Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED) ActivityCompat.requestPermissions(this,new String[]{Manifest.permission.POST_NOTIFICATIONS},44); }
}
