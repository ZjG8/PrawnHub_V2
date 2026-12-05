plugins {
    alias(libs.plugins.android.application)
}

val growthHistoryAssetsDir = layout.buildDirectory.dir("generated/growth-history-assets")
val prepareGrowthHistoryAssets = tasks.register<Copy>("prepareGrowthHistoryAssets") {
    from(rootProject.file("tools/data/prawnhub_ml_training_dataset.csv"))
    from(rootProject.file("tools/data/prawnhub_verified_growth_dataset_v1.csv"))
    from(rootProject.file("tools/data/farm_harvest_outcome_ledger_v1.csv"))
    from(rootProject.file("tools/data/prawnhub_harvest_research_contract_v1.json"))
    into(growthHistoryAssetsDir.map { it.dir("ml") })
}

if (file("google-services.json").exists()) {
    apply(plugin = "com.google.gms.google-services")
}

android {
    namespace = "com.example.prawnhub_v2"
    compileSdk {
        version = release(36) {
            minorApiLevel = 1
        }
    }

    defaultConfig {
        applicationId = "com.example.prawnhub_v2"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    sourceSets.getByName("main").assets.directories.add(growthHistoryAssetsDir.get().asFile.absolutePath)
}

tasks.named("preBuild").configure {
    dependsOn(prepareGrowthHistoryAssets)
}

dependencies {
    implementation(libs.androidx.appcompat)
    implementation(libs.androidx.core.ktx)
    implementation(libs.material)
    implementation("androidx.recyclerview:recyclerview:1.3.2")
    implementation("com.google.firebase:firebase-auth:22.3.1")
    implementation("com.google.firebase:firebase-database:20.3.1")
    implementation("com.google.firebase:firebase-messaging:23.4.1")
    implementation("com.google.firebase:firebase-functions:20.4.0")
    implementation("com.github.PhilJay:MPAndroidChart:v3.1.0")
    testImplementation(libs.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation(libs.androidx.junit)
}
