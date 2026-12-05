package com.example.prawnhub_v2;

import android.os.*;
import android.view.View;
import android.widget.*;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import com.github.mikephil.charting.charts.LineChart;
import com.github.mikephil.charting.components.*;
import com.github.mikephil.charting.data.*;
import com.google.android.material.datepicker.MaterialDatePicker;
import com.google.android.material.timepicker.*;
import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.database.*;
import java.util.*;
import java.util.concurrent.*;

/** Bounded, paginated history reader. Firebase never synchronizes the complete node. */
public class HistoryActivity extends BaseNavActivity {
    private static final String HISTORY_LOG_TAG="HistoryDebug";
    private static final String HISTORY_RENDER_LOG_TAG="HistoryRenderDebug";
    private static final int PAGE_SIZE=100,MAX_CHART_POINTS=500,DISPLAY_PAGE_SIZE=250;
    private final ExecutorService worker=Executors.newSingleThreadExecutor(); private final Handler main=new Handler(Looper.getMainLooper());
    private final Object dataLock=new Object();
    private final Calendar startDate=Calendar.getInstance(TimeZone.getTimeZone(HistoryTime.MANILA)),endDate=Calendar.getInstance(TimeZone.getTimeZone(HistoryTime.MANILA));
    private final List<HistoryItem> items=new ArrayList<>(); private final List<Record> records=new ArrayList<>(); private final Set<String> keys=new HashSet<>(); private final Set<String> recordKeys=new HashSet<>();
    private final Map<ValueEventListener,Query> pendingReads=new IdentityHashMap<>();
    private final List<RangeStream> rangeStreams=new ArrayList<>();
    private final Map<LineChart,List<Entry>> chartData=new IdentityHashMap<>();
    private DatabaseReference history; private Cursor oldest; private boolean range,loading,hasMore,hasStarted,renderScheduled,renderPending; private volatile int generation; private int rangeErrors,visibleLimit=DISPLAY_PAGE_SIZE; private String selected="all";
    private long rangeStartedAt; private boolean rangeCompletionLogged;
    private HistoryAdapter adapter; private RecyclerView historyRecycler; private TextView empty,temperatureLabel,salinityLabel,turbidityLabel,waterLabel; private Button startButton,endButton,olderButton,loadMoreRowsButton; private LineChart temperatureChart,salinityChart,turbidityChart,waterLevelChart; private DatabaseReference harvestRecords; private ValueEventListener harvestRecordsListener; private final List<HistoryItem> harvestItems=new ArrayList<>();

    @Override protected void onCreate(Bundle state){super.onCreate(state);setContentView(R.layout.activity_history);setupBottomNav();history=FirebaseDatabase.getInstance().getReference("ShrimpHub/history");harvestRecords=FirebaseDatabase.getInstance().getReference("growth/harvest_records");adapter=new HistoryAdapter();historyRecycler=findViewById(R.id.historyRecycler);LinearLayoutManager layoutManager=new LinearLayoutManager(this);historyRecycler.setLayoutManager(layoutManager);historyRecycler.setAdapter(adapter);historyRecycler.setHasFixedSize(false);historyRecycler.setNestedScrollingEnabled(true);android.util.Log.i(HISTORY_RENDER_LOG_TAG,"RecyclerView initialized="+(historyRecycler!=null)+" layoutManager="+layoutManager.getClass().getSimpleName()+" adapterAttached="+(historyRecycler.getAdapter()==adapter)+" hasFixedSize=false nestedScrolling=true activity="+getClass().getSimpleName()+"@"+System.identityHashCode(this));findViewById(R.id.backButton).setOnClickListener(v->finish());startButton=findViewById(R.id.startDateButton);endButton=findViewById(R.id.endDateButton);olderButton=findViewById(R.id.loadOlderHistoryButton);loadMoreRowsButton=findViewById(R.id.loadMoreHistoryRowsButton);empty=findViewById(R.id.historyEmptyText);temperatureChart=findViewById(R.id.temperatureChart);salinityChart=findViewById(R.id.salinityChart);turbidityChart=findViewById(R.id.turbidityChart);waterLevelChart=findViewById(R.id.waterLevelChart);temperatureLabel=findViewById(R.id.temperatureChartLabel);salinityLabel=findViewById(R.id.salinityChartLabel);turbidityLabel=findViewById(R.id.turbidityChartLabel);waterLabel=findViewById(R.id.waterLevelChartLabel);for(LineChart chart:new LineChart[]{temperatureChart,salinityChart,turbidityChart,waterLevelChart})configure(chart);historyRecycler.addOnLayoutChangeListener((v,left,top,right,bottom,oldLeft,oldTop,oldRight,oldBottom)->android.util.Log.d(HISTORY_RENDER_LOG_TAG,"RecyclerView layout width="+v.getWidth()+" height="+v.getHeight()+" visibility="+v.getVisibility()+" emptyVisibility="+empty.getVisibility()+" activity="+System.identityHashCode(this)));filters();}
    @Override protected void onStart(){super.onStart();listenHarvestRecords();if(!hasStarted){hasStarted=true;reload();}else if(loading){reload();}}
    @Override protected void onStop(){cancel();if(harvestRecordsListener!=null){harvestRecords.removeEventListener(harvestRecordsListener);harvestRecordsListener=null;}super.onStop();}
    private void listenHarvestRecords(){if(harvestRecords==null)harvestRecords=FirebaseDatabase.getInstance().getReference("growth/harvest_records");harvestRecordsListener=new ValueEventListener(){@Override public void onDataChange(@NonNull DataSnapshot snapshot){synchronized(dataLock){harvestItems.clear();for(DataSnapshot row:snapshot.getChildren()){if(!"partial".equalsIgnoreCase(text(row.child("type"))))continue;Object low=row.child("minimum_grams").getValue(),high=row.child("maximum_grams").getValue();if(!(low instanceof Number)||!(high instanceof Number))continue;long timestamp=numberLong(row.child("timestamp").getValue());String date=timestamp>0?HistoryTime.formatMillis(timestamp):"Date unavailable";String weight="Partial Harvest — "+String.format(Locale.US,"%.0f–%.0f g",((Number)low).doubleValue(),((Number)high).doubleValue());harvestItems.add(new HistoryItem("harvest:"+row.getKey(),date,"partial_harvest",0f,weight));}}render();}@Override public void onCancelled(@NonNull DatabaseError error){android.util.Log.w(HISTORY_LOG_TAG,"Partial harvest history read denied",error.toException());}};harvestRecords.addValueEventListener(harvestRecordsListener);}
    private long numberLong(Object raw){return raw instanceof Number?((Number)raw).longValue():0L;}
    private void filters(){endDate.setTimeInMillis(System.currentTimeMillis());startDate.setTimeInMillis(endDate.getTimeInMillis());startDate.add(Calendar.DAY_OF_MONTH,-7);buttons();startButton.setOnClickListener(v->pick(startDate,true));endButton.setOnClickListener(v->pick(endDate,false));findViewById(R.id.applyDateFilterButton).setOnClickListener(v->{if(!startDate.before(endDate)){empty.setText("Start date and time must be earlier than end date.");empty.setVisibility(View.VISIBLE);return;}range=true;reload();});findViewById(R.id.showAllHistoryButton).setOnClickListener(v->{range=false;reload();});olderButton.setOnClickListener(v->{if(hasMore&&!loading)page(oldest,false);});loadMoreRowsButton.setOnClickListener(v->{visibleLimit+=DISPLAY_PAGE_SIZE;render();});Spinner spinner=findViewById(R.id.sensorFilterSpinner);spinner.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"All Sensors","Temperature","Salinity","Turbidity","Water Level"}));spinner.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int i,long id){selected=filter((String)p.getItemAtPosition(i));visibleLimit=DISPLAY_PAGE_SIZE;render();}public void onNothingSelected(AdapterView<?> p){}});}
    private void reload(){
        cancel();synchronized(dataLock){items.clear();records.clear();keys.clear();recordKeys.clear();}rangeStreams.clear();rangeErrors=0;oldest=null;hasMore=false;visibleLimit=DISPLAY_PAGE_SIZE;adapter.submitList(Collections.emptyList());loadMoreRowsButton.setVisibility(View.GONE);
        if(!range){page(null,true);return;}
        long from=startDate.getTimeInMillis();
        long to=endDate.getTimeInMillis();
        rangeStartedAt=SystemClock.elapsedRealtime();rangeCompletionLogged=false;
        android.util.Log.i(HISTORY_LOG_TAG,"Exact range selectedStart="+HistoryTime.formatFilter(from)+" selectedEnd="+HistoryTime.formatFilter(to)+" startEpochMillis="+from+" endEpochMillis="+to+" startManila="+HistoryTime.formatFilter(from)+" endManila="+HistoryTime.formatFilter(to));
        for(HistoryRangeQuery.Window window:HistoryRangeQuery.forRange(from,to))rangeStreams.add(new RangeStream(window,from,to));
        if(rangeStreams.isEmpty()){empty.setText("Start date must be earlier than end date.");empty.setVisibility(View.VISIBLE);return;}
        loading=true;older();empty.setText("Searching the selected date range...");empty.setVisibility(View.VISIBLE);
        final int request=generation;
        pumpRangeReads(request);
    }

    private void page(Cursor cursor,boolean first){
        final int request=++generation;loading=true;older();empty.setText(first?"Loading history...":"Loading older records...");empty.setVisibility(View.VISIBLE);
        Query query=history.orderByChild("timestamp");
        if(cursor!=null)query=endAt(query,cursor.value,cursor.key).limitToLast(PAGE_SIZE+1);
        else query=query.limitToLast(PAGE_SIZE);
        Query requested=query;
        long readStarted=SystemClock.elapsedRealtime();
        String uid=FirebaseAuth.getInstance().getCurrentUser()==null?"NULL":FirebaseAuth.getInstance().getCurrentUser().getUid();
        android.util.Log.i(HISTORY_LOG_TAG,"History read requested uid="+uid+" path="+history.getRef()+" orderByChild=timestamp limitToLast="+PAGE_SIZE+" cursor="+(cursor==null?"none":cursor.value+"/"+cursor.key)+" request="+request);
        ValueEventListener listener=new ValueEventListener(){
            @Override public void onDataChange(@NonNull DataSnapshot snapshot){untrack(this);android.util.Log.i(HISTORY_LOG_TAG,"Snapshot received=true exists="+snapshot.exists()+" children="+snapshot.getChildrenCount()+" firebaseReadMillis="+(SystemClock.elapsedRealtime()-readStarted)+" request="+request);if(request!=generation)return;worker.execute(()->{if(request!=generation)return;Page parsed=parseSnapshot(snapshot,"timestamp",false);if(cursor!=null&&parsed.cursor!=null&&sameCursor(cursor,parsed.cursor)){parsed.items.removeIf(item->item.id.startsWith(parsed.cursor.key+":"));parsed.records.removeIf(record->record.key.equals(parsed.cursor.key));}long deduplicateStarted=SystemClock.elapsedRealtime();boolean merged=mergeRecords(parsed,request);long deduplicateMillis=SystemClock.elapsedRealtime()-deduplicateStarted;if(!merged)return;main.post(()->merge(parsed,snapshot.getChildrenCount(),request,deduplicateMillis));});}
            @Override public void onCancelled(@NonNull DatabaseError error){untrack(this);android.util.Log.e(HISTORY_LOG_TAG,"History read cancelled request="+request+" firebaseErrorCode="+error.getCode()+" message="+error.getMessage(),error.toException());if(request!=generation||!alive())return;loading=false;hasMore=false;older();empty.setText("Could not load history. Check your connection and try again.");empty.setVisibility(View.VISIBLE);}
        };
        track(requested,listener);requested.addListenerForSingleValueEvent(listener);
    }

    private void pageRange(RangeStream stream,int request){
        if(request!=generation||stream.done||stream.loading||!alive())return;
        stream.loading=true;loading=true;older();
        HistoryRangeQuery.Window window=stream.window;
        Query query=history.orderByChild(window.child);
        if(stream.cursor==null)query=startAt(query,window.lower);
        else query=startAt(query,stream.cursor.value,stream.cursor.key);
        query=endAt(query,window.upper);
        Query requested=query.limitToFirst(PAGE_SIZE);
        long readStarted=SystemClock.elapsedRealtime();
        android.util.Log.i(HISTORY_LOG_TAG,"Range read requested path="+history.getRef()+" child="+window.child+" kind="+window.kind+" lower="+window.lower+" upper="+window.upper+" cursor="+(stream.cursor==null?"none":stream.cursor.value+"/"+stream.cursor.key)+" limit="+PAGE_SIZE+" activeRangeReads=1 generation="+request);
        ValueEventListener listener=new ValueEventListener(){
            @Override public void onDataChange(@NonNull DataSnapshot snapshot){untrack(this);android.util.Log.i(HISTORY_LOG_TAG,"Range snapshot child="+window.child+" kind="+window.kind+" rows="+snapshot.getChildrenCount()+" firebaseReadMillis="+(SystemClock.elapsedRealtime()-readStarted)+" generation="+request);if(request!=generation||!alive())return;try{worker.execute(()->{if(request!=generation)return;try{Page parsed=parseSnapshot(snapshot,window.child,true);long deduplicateStarted=SystemClock.elapsedRealtime();boolean merged=mergeRecords(parsed,request,stream.from,stream.to);long deduplicateMillis=SystemClock.elapsedRealtime()-deduplicateStarted;if(!merged)return;main.post(()->mergeRange(stream,parsed,snapshot.getChildrenCount(),request,deduplicateMillis));}catch(RuntimeException error){android.util.Log.e(HISTORY_LOG_TAG,"Range record processing failed child="+window.child+" generation="+request,error);main.post(()->failRangePage(stream,request,error));}});}catch(RejectedExecutionException error){android.util.Log.e(HISTORY_LOG_TAG,"Range processing executor rejected page generation="+request,error);failRangePage(stream,request,error);}}
            @Override public void onCancelled(@NonNull DatabaseError error){untrack(this);android.util.Log.e(HISTORY_LOG_TAG,"Range read cancelled child="+window.child+" kind="+window.kind+" generation="+request+" message="+error.getMessage(),error.toException());if(request!=generation||!alive())return;stream.loading=false;stream.done=true;rangeErrors++;if(!advanceRange(stream,request)){finishRangeIfDone(request);render();}}
        };
        track(requested,listener);requested.addListenerForSingleValueEvent(listener);
    }

    private Page parseSnapshot(DataSnapshot root,String cursorField,boolean cursorFromLast){
        long parseStarted=SystemClock.elapsedRealtime();
        Page page=new Page();DataSnapshot first=null,last=null;long timestampConversionMillis=0L,recordDecodeMillis=0L;int parsedRecords=0,skippedMissingTimestamp=0,usedKeyTimestamp=0,skippedMissingKey=0,skippedUnknownParameter=0,skippedMissingValue=0,skippedInvalidNumeric=0;
        for(DataSnapshot row:root.getChildren()){
            if(first==null)first=row;last=row;String id=row.getKey();if(id==null){page.ignored++;skippedMissingKey++;continue;}
            long timestampStarted=SystemClock.elapsedRealtime();
            Object raw=row.child("timestamp").getValue();String timestamp=raw==null?text(row.child("time")):String.valueOf(raw);long time=HistoryTime.parseMillis(timestamp);
            if(time<=0&&row.child("time").getValue()!=null){String fallback=text(row.child("time"));long fallbackTime=HistoryTime.parseMillis(fallback);if(fallbackTime>0){timestamp=fallback;time=fallbackTime;}}
            if(time<=0&&raw==null&&row.child("time").getValue()==null){long keyTime=HistoryTime.parseMillis(id);if(keyTime>0){timestamp=id;time=keyTime;usedKeyTimestamp++;}}
            timestampConversionMillis+=SystemClock.elapsedRealtime()-timestampStarted;
            if(time<=0){page.ignored++;skippedMissingTimestamp++;continue;}
            long recordStarted=SystemClock.elapsedRealtime();Float temp=num(row.child("temperature")),sal=num(row.child("tds")),turb=num(row.child("turbidity")),water=num(row.child("waterLevel"));
            if(temp!=null||sal!=null||turb!=null||water!=null){add(page.items,id,timestamp,time,"temp",temp,"Normal");add(page.items,id,timestamp,time,"salinity",sal,"Normal");add(page.items,id,timestamp,time,"turbidity",turb,"Normal");add(page.items,id,timestamp,time,"water_level",water,"Normal");page.records.add(new Record(id,time,temp,sal,turb,water));parsedRecords++;}
            else{String parameter=normalize(text(row.child("param_type")));if(parameter==null)parameter=infer(id);if(parameter==null){page.ignored++;skippedUnknownParameter++;recordDecodeMillis+=SystemClock.elapsedRealtime()-recordStarted;continue;}Object rawValue=row.child("rec_val").getValue();if(rawValue==null)rawValue=row.child("value").getValue();Float value=number(rawValue);if(rawValue!=null&&value==null)skippedInvalidNumeric++;if(value==null){page.ignored++;skippedMissingValue++;recordDecodeMillis+=SystemClock.elapsedRealtime()-recordStarted;continue;}add(page.items,id,timestamp,time,parameter,value,status(text(row.child("status"))));page.records.add(Record.legacy(id,time,parameter,value));parsedRecords++;}
            recordDecodeMillis+=SystemClock.elapsedRealtime()-recordStarted;
        }
        DataSnapshot cursorSnapshot=cursorFromLast?last:(root.getChildrenCount()>=PAGE_SIZE?first:last);
        if(cursorSnapshot!=null&&cursorSnapshot.getKey()!=null)page.cursor=new Cursor(cursorSnapshot.child(cursorField).getValue(),cursorSnapshot.getKey());
        android.util.Log.i(HISTORY_LOG_TAG,"Parse completed snapshotChildren="+root.getChildrenCount()+" parsedRecords="+parsedRecords+" skippedRecords="+page.ignored+" skippedReasons={invalidOrMissingTimestamp:"+skippedMissingTimestamp+",missingKey:"+skippedMissingKey+",unknownParameter:"+skippedUnknownParameter+",missingValue:"+skippedMissingValue+",invalidNumericValue:"+skippedInvalidNumeric+"} unixTimestampFallbackFromNumericKey="+usedKeyTimestamp+" generatedSensorItems="+page.items.size()+" timestampConversionMillis="+timestampConversionMillis+" recordDecodeMillis="+recordDecodeMillis+" parseTotalMillis="+(SystemClock.elapsedRealtime()-parseStarted));
        return page;
    }

    private void merge(Page page,long count,int request,long mergeMillis){
        if(request!=generation||!alive())return;Cursor previous=oldest;oldest=page.cursor;loading=false;hasMore=page.cursor!=null&&count>=PAGE_SIZE&&(!sameCursor(previous,page.cursor)||previous==null);older();
        int uniqueRecords,uniqueItems;boolean noItems;synchronized(dataLock){uniqueRecords=recordKeys.size();uniqueItems=keys.size();noItems=items.isEmpty();}android.util.Log.i(HISTORY_LOG_TAG,"Page merged rows="+count+" request="+request+" uniqueRecordsLoaded="+uniqueRecords+" uniqueSensorItemsLoaded="+uniqueItems+" mergeDeduplicateMillis="+mergeMillis+" hasMore="+hasMore);
        render();
    }

    private void mergeRange(RangeStream stream,Page page,long count,int request,long mergeMillis){
        if(request!=generation||!alive())return;
        Cursor previous=stream.cursor;stream.cursor=page.cursor;stream.loading=false;
        boolean streamComplete=page.cursor==null||count<PAGE_SIZE||sameCursor(previous,page.cursor);
        if(streamComplete){
            stream.done=true;
            if(count>=PAGE_SIZE&&sameCursor(previous,page.cursor)){rangeErrors++;}
        }
        int uniqueRecords;synchronized(dataLock){uniqueRecords=recordKeys.size();}android.util.Log.i(HISTORY_LOG_TAG,"Range page merged child="+stream.window.child+" rows="+count+" totalUniqueRecords="+uniqueRecords+" mergeDeduplicateMillis="+mergeMillis+" streamDone="+stream.done+" generation="+request);
        render();
        if(streamComplete&&advanceRange(stream,request))return;
        finishRangeIfDone(request);pumpRangeReads(request);
    }

    private void pumpRangeReads(int request){
        if(request!=generation||!alive())return;
        for(RangeStream stream:rangeStreams){if(!stream.done&&!stream.loading){pageRange(stream,request);return;}}
    }

    private boolean mergeRecords(Page page,int request){return mergeRecords(page,request,Long.MIN_VALUE,Long.MAX_VALUE);}
    private boolean mergeRecords(Page page,int request,long from,long to){
        synchronized(dataLock){if(request!=generation)return false;for(HistoryItem item:page.items)if(HistoryTime.isWithinRange(item.timestampMillis,from,to)&&keys.add(item.id))items.add(item);
        for(Record record:page.records)if(HistoryTime.isWithinRange(record.time,from,to)&&recordKeys.add(record.key))records.add(record);return true;}
    }

    private void finishRangeIfDone(int request){
        if(request!=generation)return;loading=false;
        for(RangeStream stream:rangeStreams)if(!stream.done){loading=true;break;}
        older();
        boolean noItems;int uniqueRecords;synchronized(dataLock){noItems=items.isEmpty();uniqueRecords=recordKeys.size();}
        if(!loading&&!rangeCompletionLogged){rangeCompletionLogged=true;android.util.Log.i(HISTORY_LOG_TAG,"Range load complete elapsedMillis="+(SystemClock.elapsedRealtime()-rangeStartedAt)+" uniqueRecords="+uniqueRecords+" queryWindows="+rangeStreams.size()+" failedWindows="+rangeErrors+" generation="+request);}
        if(!loading&&rangeErrors>0&&noItems){empty.setText("Could not completely load this date range. Check your connection and try again.");empty.setVisibility(View.VISIBLE);}
        else if(!loading&&rangeErrors>0){empty.setText("Some history pages could not be loaded; these results may be incomplete.");empty.setVisibility(View.VISIBLE);}
        else if(!loading&&noItems){empty.setText("No records found for the selected date range.");empty.setVisibility(View.VISIBLE);}
    }

    private void failRangePage(RangeStream stream,int request,RuntimeException error){
        if(request!=generation||!alive())return;
        stream.loading=false;stream.done=true;rangeErrors++;
        android.util.Log.e(HISTORY_LOG_TAG,"Range page marked failed generation="+request+" window="+stream.window.child+" lower="+stream.window.lower+" upper="+stream.window.upper,error);
        if(advanceRange(stream,request))return;
        finishRangeIfDone(request);render();
    }

    private boolean advanceRange(RangeStream stream,int request){
        int index=rangeStreams.indexOf(stream);
        if(index>=0&&index+1<rangeStreams.size()){pageRange(rangeStreams.get(index+1),request);return true;}
        if(index==0&&items.isEmpty()){
            HistoryRangeQuery.Window numeric=new HistoryRangeQuery.Window("timestamp",HistoryRangeQuery.Kind.NUMBER,(double)Math.floorDiv(stream.from,1000L),(double)Math.floorDiv(stream.to,1000L));
            RangeStream fallback=new RangeStream(numeric,stream.from,stream.to);rangeStreams.add(fallback);pageRange(fallback,request);return true;
        }
        return false;
    }

    private static boolean sameCursor(Cursor left,Cursor right){return left!=null&&right!=null&&left.key.equals(right.key)&&Objects.equals(left.value,right.value);}
    private static Query startAt(Query query,Object value){return value instanceof Number?query.startAt(((Number)value).doubleValue()):query.startAt(String.valueOf(value));}
    private static Query startAt(Query query,Object value,String key){return value instanceof Number?query.startAt(((Number)value).doubleValue(),key):query.startAt(value==null?null:String.valueOf(value),key);}
    private static Query endAt(Query query,Object value){return value instanceof Number?query.endAt(((Number)value).doubleValue()):query.endAt(String.valueOf(value));}
    private static Query endAt(Query query,Object value,String key){return value instanceof Number?query.endAt(((Number)value).doubleValue(),key):query.endAt(value==null?null:String.valueOf(value),key);}
    private void track(Query query,ValueEventListener listener){pendingReads.put(listener,query);}
    private void untrack(ValueEventListener listener){pendingReads.remove(listener);}
    private void render(){
        if(!alive())return;
        if(renderScheduled){renderPending=true;return;}
        renderScheduled=true;
        final int request=generation;
        final String current=selected;
        final int rowLimit=visibleLimit;
        final long from=range?startDate.getTimeInMillis():Long.MIN_VALUE;
        final long to=range?endDate.getTimeInMillis():Long.MAX_VALUE;
        try{
            worker.execute(()->{
                if(request!=generation){main.post(()->{renderScheduled=false;renderPending=false;render();});return;}
                long started=SystemClock.elapsedRealtime();
                List<HistoryItem> matching=new ArrayList<>();
                List<Record> recordCopy;
                synchronized(dataLock){
                    recordCopy=new ArrayList<>(records);
                    for(HistoryItem item:items){
                        if(HistoryTime.isWithinRange(item.timestampMillis,from,to)&&matches(item.parameter,current))matching.add(item);
                    }
                }
                synchronized(dataLock){for(HistoryItem item:harvestItems)if(HistoryTime.isWithinRange(item.timestampMillis,from,to)&&matches(item.parameter,current))matching.add(item);}
                matching.sort((left,right)->Long.compare(right.timestampMillis,left.timestampMillis));
                int displayCount=Math.min(rowLimit,matching.size());
                List<HistoryItem> displayRows=new ArrayList<>(matching.subList(0,displayCount));
                List<Record> filteredRecords=new ArrayList<>();
                for(Record record:recordCopy)if(HistoryTime.isWithinRange(record.time,from,to))filteredRecords.add(record);
                Points chartPoints=points(filteredRecords);
                long processingMillis=SystemClock.elapsedRealtime()-started;
                int available=matching.size();
                main.post(()->{
                    renderScheduled=false;
                    if(!alive())return;
                    if(request!=generation){renderPending=false;render();return;}
                    adapter.submitList(displayRows,()->{if(renderPending){renderPending=false;render();}});
                    loadMoreRowsButton.setVisibility(available>displayRows.size()?View.VISIBLE:View.GONE);
                    loadMoreRowsButton.setText("Load More Rows ("+(available-displayRows.size())+" remaining)");
                    android.util.Log.i(HISTORY_LOG_TAG,"Progressive render submitted="+displayRows.size()+" available="+available+" records="+recordCopy.size()+" processingMillis="+processingMillis+" loading="+loading+" generation="+request);
                    if(displayRows.isEmpty()){
                        empty.setVisibility(View.VISIBLE);
                        if(loading)empty.setText("Searching the selected date range...");
                        else if(rangeErrors>0)empty.setText("Could not completely load this date range. Check your connection and try again.");
                        else empty.setText(range?"No records found for the selected date range.":"No history records loaded yet.");
                    }else if(loading){
                        empty.setText("Showing "+displayRows.size()+" records. More history is loading...");
                        empty.setVisibility(View.VISIBLE);
                    }else if(rangeErrors>0){
                        empty.setText("Some history pages could not be loaded; these results may be incomplete.");
                        empty.setVisibility(View.VISIBLE);
                    }else empty.setVisibility(View.GONE);
                    chart(temperatureLabel,temperatureChart,chartPoints.temp,"Temperature","temp",R.color.alert_yellow,current);
                    chart(salinityLabel,salinityChart,chartPoints.sal,"Salinity","salinity",R.color.brand_primary,current);
                    chart(turbidityLabel,turbidityChart,chartPoints.turb,"Turbidity","turbidity",R.color.alert_red,current);
                    chart(waterLabel,waterLevelChart,chartPoints.water,"Water Level","water_level",R.color.status_green,current);
                });
            });
        }catch(RejectedExecutionException error){
            renderScheduled=false;
            android.util.Log.e(HISTORY_LOG_TAG,"History render rejected generation="+request,error);
        }
    }    private Points points(List<Record> source){List<Entry> a=new ArrayList<>(),b=new ArrayList<>(),c=new ArrayList<>(),d=new ArrayList<>();for(Record r:source){float x=r.time/1000f;entry(a,x,r.temp);entry(b,x,r.sal);entry(c,x,r.turb);entry(d,x,r.water);}return new Points(sample(a),sample(b),sample(c),sample(d));}
    private List<Entry> sample(List<Entry> source){if(source.size()<=MAX_CHART_POINTS)return source;List<Entry> out=new ArrayList<>(MAX_CHART_POINTS);double step=(source.size()-1d)/(MAX_CHART_POINTS-1d);for(int i=0;i<MAX_CHART_POINTS;i++)out.add(source.get((int)Math.round(i*step)));return out;}
    private void configure(LineChart chart){chart.setNoDataText("No sensor data available.");chart.setTouchEnabled(true);chart.setDragEnabled(true);chart.setScaleEnabled(false);chart.setDrawGridBackground(false);chart.getAxisRight().setEnabled(false);chart.getXAxis().setTextColor(getColor(R.color.text_secondary));chart.getAxisLeft().setTextColor(getColor(R.color.text_secondary));chart.getLegend().setTextColor(getColor(R.color.text_primary));chart.getLegend().setForm(Legend.LegendForm.LINE);Description d=new Description();d.setText("");chart.setDescription(d);}
    private void chart(TextView label,LineChart chart,List<Entry> values,String title,String parameter,int color,String current){boolean visible="all".equals(current)||parameter.equals(current);label.setVisibility(visible?View.VISIBLE:View.GONE);chart.setVisibility(visible?View.VISIBLE:View.GONE);if(!visible)return;long chartStarted=SystemClock.elapsedRealtime();List<Entry> previous=chartData.get(chart);if(previous!=null&&samePoints(previous,values)){android.util.Log.d(HISTORY_RENDER_LOG_TAG,"Chart unchanged title="+title+" points="+values.size()+" applyMillis="+(SystemClock.elapsedRealtime()-chartStarted));return;}chartData.put(chart,new ArrayList<>(values));if(values.isEmpty()){chart.clear();chart.invalidate();android.util.Log.i(HISTORY_RENDER_LOG_TAG,"Chart cleared title="+title+" applyMillis="+(SystemClock.elapsedRealtime()-chartStarted));return;}int resolved=getColor(color);LineDataSet set=new LineDataSet(values,title);set.setColor(resolved);set.setCircleColor(resolved);set.setLineWidth(2f);set.setCircleRadius(2f);set.setDrawValues(false);set.setDrawCircles(values.size()<=100);chart.setData(new LineData(set));chart.invalidate();android.util.Log.i(HISTORY_RENDER_LOG_TAG,"Chart updated title="+title+" points="+values.size()+" applyMillis="+(SystemClock.elapsedRealtime()-chartStarted));}
    private static boolean samePoints(List<Entry> left,List<Entry> right){if(left.size()!=right.size())return false;for(int i=0;i<left.size();i++){Entry a=left.get(i),b=right.get(i);if(Float.compare(a.getX(),b.getX())!=0||Float.compare(a.getY(),b.getY())!=0)return false;}return true;}
    private void older(){olderButton.setVisibility(hasMore||loading?View.VISIBLE:View.GONE);olderButton.setEnabled(hasMore&&!loading);olderButton.setText(loading?"Loading…":"Load Older Records");}
    private void pick(Calendar target,boolean start){MaterialDatePicker<Long> picker=MaterialDatePicker.Builder.datePicker().setTitleText(start?"Start Date":"End Date").setSelection(HistoryTime.pickerSelectionMillis(target.getTimeInMillis())).build();picker.addOnPositiveButtonClickListener(value->{Calendar chosen=Calendar.getInstance(TimeZone.getTimeZone(HistoryTime.MANILA));chosen.setTimeInMillis(HistoryTime.pickerDateStartMillis(value));target.set(chosen.get(Calendar.YEAR),chosen.get(Calendar.MONTH),chosen.get(Calendar.DAY_OF_MONTH));time(target,start);});picker.show(getSupportFragmentManager(),start?"start_date_picker":"end_date_picker");}
    private void time(Calendar target,boolean start){MaterialTimePicker picker=new MaterialTimePicker.Builder().setTimeFormat(TimeFormat.CLOCK_12H).setTitleText(start?"Start Time":"End Time").setHour(target.get(Calendar.HOUR_OF_DAY)).setMinute(target.get(Calendar.MINUTE)).build();picker.addOnPositiveButtonClickListener(v->{target.set(Calendar.HOUR_OF_DAY,picker.getHour());target.set(Calendar.MINUTE,picker.getMinute());target.set(Calendar.SECOND,start?0:59);target.set(Calendar.MILLISECOND,start?0:999);buttons();});picker.show(getSupportFragmentManager(),start?"start_time_picker":"end_time_picker");}
    private void buttons(){startButton.setText(HistoryTime.formatFilter(startDate.getTimeInMillis()));endButton.setText(HistoryTime.formatFilter(endDate.getTimeInMillis()));}
    private boolean alive(){return !isFinishing()&&!isDestroyed();}
    private void cancel(){generation++;for(Map.Entry<ValueEventListener,Query> read:new ArrayList<>(pendingReads.entrySet()))read.getValue().removeEventListener(read.getKey());pendingReads.clear();rangeStreams.clear();loading=false;}
    private static boolean matches(String p,String f){return "all".equals(f)||f.equals(p);}private static void entry(List<Entry> out,float x,Float y){if(y!=null)out.add(new Entry(x,y));}private static void add(List<HistoryItem> out,String id,String time,long timeMillis,String p,Float v,String state){if(v!=null)out.add(new HistoryItem(id+":"+p,time,timeMillis,p,v,state));}private static Float num(DataSnapshot s){return number(s.getValue());}private static Float number(Object v){try{float parsed=v instanceof Number?((Number)v).floatValue():v==null?Float.NaN:Float.parseFloat(String.valueOf(v).trim());return Float.isFinite(parsed)?parsed:null;}catch(NumberFormatException e){return null;}}private static String text(DataSnapshot s){Object v=s.getValue();return v==null?null:String.valueOf(v);}private static String status(String s){return s==null||s.trim().isEmpty()?"Important alert":s;}private static String filter(String s){if("Temperature".equals(s))return "temp";if("Salinity".equals(s))return "salinity";if("Turbidity".equals(s))return "turbidity";if("Water Level".equals(s))return "water_level";return "all";}private static String normalize(String s){if(s==null)return null;String p=s.trim().toLowerCase(Locale.US);if("temperature".equals(p))return "temp";if("tds".equals(p))return "salinity";if("waterlevel".equals(p)||"water".equals(p))return "water_level";return p;}private static String infer(String s){String p=s.toLowerCase(Locale.US);if(p.contains("temp"))return "temp";if(p.contains("sal"))return "salinity";if(p.contains("turb"))return "turbidity";return p.contains("water")?"water_level":null;}@Override protected void onDestroy(){cancel();worker.shutdownNow();super.onDestroy();}
    private static final class Cursor{final Object value;final String key;Cursor(Object v,String k){value=v;key=k;}}
    private static final class RangeStream{final HistoryRangeQuery.Window window;final long from,to;Cursor cursor;boolean loading,done;RangeStream(HistoryRangeQuery.Window window,long from,long to){this.window=window;this.from=from;this.to=to;}}
    private static final class Page{final List<HistoryItem> items=new ArrayList<>();final List<Record> records=new ArrayList<>();Cursor cursor;int ignored;}
    private static final class Points{final List<Entry> temp,sal,turb,water;Points(List<Entry>a,List<Entry>b,List<Entry>c,List<Entry>d){temp=a;sal=b;turb=c;water=d;}}
    private static final class Record{final String key;final long time;final Float temp,sal,turb,water;Record(String k,long t,Float a,Float b,Float c,Float d){key=k;time=t;temp=a;sal=b;turb=c;water=d;}static Record legacy(String k,long t,String p,Float v){return new Record(k,t,"temp".equals(p)?v:null,"salinity".equals(p)?v:null,"turbidity".equals(p)?v:null,"water_level".equals(p)?v:null);}}
}
