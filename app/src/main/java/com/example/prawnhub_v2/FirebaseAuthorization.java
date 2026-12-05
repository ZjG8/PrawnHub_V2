package com.example.prawnhub_v2;

import android.app.Activity;
import android.content.Intent;
import android.widget.Toast;
import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.auth.FirebaseUser;
import com.google.firebase.auth.GetTokenResult;

/** Refreshes Firebase custom claims before allowing a protected UI route. */
public final class FirebaseAuthorization {
    public interface Callback { void onAuthorized(String role); }
    private FirebaseAuthorization() { }

    public static void require(Activity activity, String requiredRole, Callback callback) {
        FirebaseUser user = FirebaseAuth.getInstance().getCurrentUser();
        if (user == null) { deny(activity); return; }
        user.getIdToken(true).addOnSuccessListener(result -> {
            String role = AuthorizationClaims.enabledRole(result.getClaims());
            if (AuthorizationClaims.permits(role, requiredRole)) callback.onAuthorized(role);
            else deny(activity);
        }).addOnFailureListener(error -> deny(activity));
    }

    private static void deny(Activity activity) {
        FirebaseAuth.getInstance().signOut();
        Toast.makeText(activity, "Your account is not authorized for this screen.", Toast.LENGTH_LONG).show();
        Intent intent = new Intent(activity, RoleSelectionActivity.class);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        activity.startActivity(intent);
        activity.finish();
    }
}
