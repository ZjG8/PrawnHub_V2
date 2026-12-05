package com.example.prawnhub_v2;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.DiffUtil;
import androidx.recyclerview.widget.ListAdapter;
import androidx.recyclerview.widget.RecyclerView;

import java.util.Locale;

public class HistoryAdapter extends ListAdapter<HistoryItem, HistoryAdapter.HistoryViewHolder> {
    private static final String RENDER_LOG_TAG = "HistoryRenderDebug";
    private int lastLoggedCount = -1;

    public HistoryAdapter() {
        super(new DiffUtil.ItemCallback<HistoryItem>() {
            @Override public boolean areItemsTheSame(@NonNull HistoryItem oldItem, @NonNull HistoryItem newItem) {
                return oldItem.id.equals(newItem.id);
            }
            @Override public boolean areContentsTheSame(@NonNull HistoryItem oldItem, @NonNull HistoryItem newItem) {
                return oldItem.timestamp.equals(newItem.timestamp)
                        && oldItem.parameter.equals(newItem.parameter)
                        && Float.compare(oldItem.value, newItem.value) == 0
                        && oldItem.status.equals(newItem.status)
                        && java.util.Objects.equals(oldItem.displayValue, newItem.displayValue);
            }
        });
    }

    @NonNull
    @Override
    public HistoryViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        try {
            View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_history, parent, false);
            android.util.Log.d(RENDER_LOG_TAG, "onCreateViewHolder layout=item_history width=" + view.getLayoutParams().width
                    + " height=" + view.getLayoutParams().height);
            return new HistoryViewHolder(view);
        } catch (RuntimeException error) {
            android.util.Log.e(RENDER_LOG_TAG, "History item inflation failed", error);
            throw error;
        }
    }

    @Override
    public void onBindViewHolder(@NonNull HistoryViewHolder holder, int position) {
        try {
            HistoryItem item = getItem(position);
            holder.parameter.setText("Sensor: " + formatParameter(item.parameter));
            holder.timestamp.setText("Timestamp: " + (item.timestampMillis > 0L
                    ? HistoryTime.formatMillis(item.timestampMillis) : HistoryTime.format(item.timestamp)));
            holder.value.setText(item.displayValue != null ? item.displayValue : String.format(Locale.US, "Value: %.1f%s", item.value, unitFor(item.parameter)));
            holder.status.setText("partial_harvest".equals(item.parameter) ? item.status : "Status: " + item.status);
            if (android.util.Log.isLoggable(RENDER_LOG_TAG, android.util.Log.VERBOSE)) {
                android.util.Log.v(RENDER_LOG_TAG, "onBindViewHolder position=" + position + " id=" + item.id
                        + " parameter=" + item.parameter + " value=" + item.value);
            }
        } catch (RuntimeException error) {
            android.util.Log.e(RENDER_LOG_TAG, "History item binding failed position=" + position, error);
            throw error;
        }
    }

    @Override
    public int getItemCount() {
        int count = super.getItemCount();
        if (count != lastLoggedCount) {
            lastLoggedCount = count;
            android.util.Log.d(RENDER_LOG_TAG, "Adapter getItemCount=" + count);
        }
        return count;
    }

    private String formatParameter(String raw) {
        if (raw == null || raw.isEmpty()) {
            return "Unknown";
        }
        if ("temp".equals(raw) || "temperature".equals(raw)) return "Temperature";
        if ("salinity".equals(raw) || "tds".equals(raw)) return "Salinity";
        if ("turbidity".equals(raw)) return "Turbidity";
        if ("water_level".equals(raw) || "waterLevel".equals(raw)) return "Water Level";
        if ("partial_harvest".equals(raw)) return "Partial Harvest";
        return raw.replace("_", " ");
    }

    private String unitFor(String parameter) {
        if ("temp".equals(parameter) || "temperature".equals(parameter)) return " C";
        if ("salinity".equals(parameter) || "tds".equals(parameter)) return " ppt";
        if ("turbidity".equals(parameter)) return "";
        if ("water_level".equals(parameter) || "waterLevel".equals(parameter)) return " cm";
        return "";
    }

    static class HistoryViewHolder extends RecyclerView.ViewHolder {
        final TextView parameter;
        final TextView timestamp;
        final TextView value;
        final TextView status;

        HistoryViewHolder(@NonNull View itemView) {
            super(itemView);
            parameter = itemView.findViewById(R.id.historyParam);
            timestamp = itemView.findViewById(R.id.historyTimestamp);
            value = itemView.findViewById(R.id.historyValue);
            status = itemView.findViewById(R.id.historyStatus);
        }
    }
}
