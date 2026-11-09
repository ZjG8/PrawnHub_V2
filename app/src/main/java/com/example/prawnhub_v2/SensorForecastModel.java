package com.example.prawnhub_v2;

import android.content.Context;
import android.util.Log;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Offline evaluator for artifacts exported by tools/train_sensor_forecast.py. */
public final class SensorForecastModel {
    private static final String TAG = "PrawnHubML";
    private static final String[] REQUIRED_FEATURES = {"temperature_lag_1","temperature_lag_2","temperature_lag_4","temperature_mean_4","tds_lag_1","tds_lag_2","tds_lag_4","tds_mean_4","turbidity_lag_1","turbidity_lag_2","turbidity_lag_4","turbidity_mean_4","waterLevel_lag_1","waterLevel_lag_2","waterLevel_lag_4","waterLevel_mean_4","hour_sin","hour_cos","day_of_week"};
    public static final class Reading {
        public final long timestamp; public final Float temperature, tds, turbidity, waterLevel;
        public Reading(long timestamp, Float temperature, Float tds, Float turbidity, Float waterLevel) { this.timestamp=timestamp; this.temperature=temperature; this.tds=tds; this.turbidity=turbidity; this.waterLevel=waterLevel; }
    }
    public static final class Result {
        public final boolean available; public final String status; public final long predictionTime; public final Map<String, Float> values;
        private Result(boolean available, String status, long predictionTime, Map<String, Float> values) { this.available=available; this.status=status; this.predictionTime=predictionTime; this.values=Collections.unmodifiableMap(new HashMap<>(values)); }
        static Result unavailable(String status) { return new Result(false,status,0,Collections.emptyMap()); }
    }
    private final JSONObject artifact;
    private SensorForecastModel(JSONObject artifact) { this.artifact=artifact; }

    public static SensorForecastModel load(Context context) {
        try (InputStream input=context.getAssets().open("sensor_forecast_model.json")) {
            ByteArrayOutputStream bytes=new ByteArrayOutputStream(); byte[] buffer=new byte[4096]; int count;
            while((count=input.read(buffer))!=-1) bytes.write(buffer,0,count);
            JSONObject artifact=new JSONObject(bytes.toString("UTF-8")); validate(artifact);
            Log.i(TAG,"Loaded sensor forecast model: "+bytes.size()+" bytes, targets="+artifact.getJSONObject("targets").length());
            return new SensorForecastModel(artifact);
        } catch (Exception error) { Log.e(TAG,"Could not load sensor_forecast_model.json",error); return null; }
    }
    private static void validate(JSONObject artifact) throws Exception {
        if(artifact.getInt("format")!=1 || artifact.getInt("horizon_minutes")!=60 || artifact.getInt("interval_minutes")!=15) throw new IllegalArgumentException("Unsupported model format or forecast horizon.");
        JSONArray names=artifact.getJSONArray("feature_names"); if(names.length()!=REQUIRED_FEATURES.length) throw new IllegalArgumentException("Unexpected feature count.");
        for(int i=0;i<REQUIRED_FEATURES.length;i++) if(!REQUIRED_FEATURES[i].equals(names.getString(i))) throw new IllegalArgumentException("Unexpected feature order at index "+i+".");
        JSONObject targets=artifact.getJSONObject("targets"); if(targets.length()==0) throw new IllegalArgumentException("Model has no deployable targets.");
        for(java.util.Iterator<String> keys=targets.keys();keys.hasNext();) { JSONObject target=targets.getJSONObject(keys.next()); JSONArray trees=target.getJSONArray("trees"); if(trees.length()==0) throw new IllegalArgumentException("Target has no trees."); JSONObject tree=trees.getJSONObject(0); if(!tree.has("left")||!tree.has("right")||!tree.has("feature")||!tree.has("threshold")||!tree.has("value")) throw new IllegalArgumentException("Tree schema is incomplete."); }
    }
    public Result predict(List<Reading> source) {
        if(artifact==null) return Result.unavailable("Forecast unavailable: no trained model is installed.");
        if(source==null||source.size()<5) return Result.unavailable("Forecast unavailable: more recent readings are needed.");
        try {
            List<Reading> readings=new ArrayList<>(source); readings.sort((a,b)->Long.compare(a.timestamp,b.timestamp));
            Reading latest=readings.get(readings.size()-1); double[] features=features(readings,latest.timestamp);
            if(features==null) return Result.unavailable("Forecast unavailable: recent readings are incomplete.");
            JSONObject targets=artifact.getJSONObject("targets"); Map<String,Float> output=new HashMap<>();
            for(String target:new String[]{"temperature","tds","turbidity","waterLevel"}) if(targets.has(target)) output.put(target,(float)forest(targets.getJSONObject(target).getJSONArray("trees"),features));
            if(output.isEmpty()) return Result.unavailable("Forecast unavailable: this model did not beat the baseline.");
            Log.i(TAG,"Generated one-hour forecast for "+output.keySet());
            return new Result(true,"Offline model forecast",latest.timestamp+3_600_000L,output);
        } catch(Exception error) { Log.e(TAG,"Forecast inference failed",error); return Result.unavailable("Forecast unavailable: model data is invalid."); }
    }
    private double[] features(List<Reading> readings,long latestTime) throws Exception {
        Map<Long,Reading> bySlot=new HashMap<>(); for(Reading r:readings) bySlot.put(r.timestamp/900_000L,r);
        long slot=latestTime/900_000L; JSONObject first=artifact.getJSONObject("targets"); String any=first.keys().hasNext()?first.keys().next():null; if(any==null)return null;
        JSONArray names=artifact.getJSONArray("feature_names"); double[] out=new double[names.length()];
        for(int i=0;i<names.length();i++){String name=names.getString(i); if("hour_sin".equals(name)||"hour_cos".equals(name)||"day_of_week".equals(name)){java.util.Calendar c=java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone("UTC"));c.setTimeInMillis(latestTime);double minutes=c.get(java.util.Calendar.HOUR_OF_DAY)*60+c.get(java.util.Calendar.MINUTE);out[i]="hour_sin".equals(name)?Math.sin(2*Math.PI*minutes/1440):"hour_cos".equals(name)?Math.cos(2*Math.PI*minutes/1440):c.get(java.util.Calendar.DAY_OF_WEEK)-1;continue;} String[] parts=name.split("_"); String target=parts[0].equals("water")?"waterLevel":parts[0]; int lag=Integer.parseInt(parts[parts.length-1]); if(name.contains("mean")){double total=0;for(int j=1;j<=lag;j++){Float v=value(bySlot.get(slot-j),target);if(v==null)return null;total+=v;}out[i]=total/lag;}else{Float v=value(bySlot.get(slot-lag),target);if(v==null)return null;out[i]=v;}}
        return out;
    }
    private static Float value(Reading r,String target){if(r==null)return null;return "temperature".equals(target)?r.temperature:"tds".equals(target)?r.tds:"turbidity".equals(target)?r.turbidity:r.waterLevel;}
    private static double forest(JSONArray trees,double[] features) throws Exception {double sum=0;for(int i=0;i<trees.length();i++)sum+=tree(trees.getJSONObject(i),features);return sum/trees.length();}
    private static double tree(JSONObject tree,double[] features) throws Exception {JSONArray left=tree.getJSONArray("left"),right=tree.getJSONArray("right"),feature=tree.getJSONArray("feature"),threshold=tree.getJSONArray("threshold"),value=tree.getJSONArray("value");int node=0;while(left.getInt(node)!=-1){node=features[feature.getInt(node)]<=threshold.getDouble(node)?left.getInt(node):right.getInt(node);}return value.getDouble(node);}
}
