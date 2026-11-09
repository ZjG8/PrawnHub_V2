package com.example.prawnhub_v2;

import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;

import androidx.appcompat.app.AppCompatActivity;
// welcome
public class WelcomeActivity extends AppCompatActivity {
    private boolean openingRoleSelection;
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_welcome);

        Button getStartedButton = findViewById(R.id.getStartedButton);
        getStartedButton.setOnClickListener(view -> {
            if (openingRoleSelection) {
                return;
            }
            openingRoleSelection = true;
            getStartedButton.setEnabled(false);
            startActivity(new Intent(this, RoleSelectionActivity.class));
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        openingRoleSelection = false;
        Button getStartedButton = findViewById(R.id.getStartedButton);
        getStartedButton.setEnabled(true);
    }
}
