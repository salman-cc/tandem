plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Keep credentials outside the repository. Legacy ASEXT_* names remain supported.
fun secret(name: String): String? = System.getenv(name) ?: (project.findProperty(name) as String?)
    ?: System.getenv(name.replaceFirst("TANDEM_", "ASEXT_"))
    ?: (project.findProperty(name.replaceFirst("TANDEM_", "ASEXT_")) as String?)
val releaseKeystore = secret("TANDEM_KEYSTORE")?.let { file(it) }?.takeIf { it.isFile }
val debugRelease = providers.gradleProperty("tandem.allowDebugRelease").orNull == "true"
val releaseFields = listOf("TANDEM_KEYSTORE", "TANDEM_KEYSTORE_PASSWORD", "TANDEM_KEY_ALIAS")
val anyReleaseCredentials = releaseFields.any { !secret(it).isNullOrBlank() }
val hasReleaseCredentials = releaseKeystore != null && releaseFields.all { !secret(it).isNullOrBlank() }

android {
    namespace = "io.github.saharshbaiju.tandem"
    compileSdk = 36

    defaultConfig {
        applicationId = "io.github.saharshbaiju.tandem"
        minSdk = 26
        targetSdk = 36
        versionCode = 10
        versionName = "0.6.2"
    }


    signingConfigs {
        if (hasReleaseCredentials) {
            create("release") {
                storeFile = releaseKeystore
                storePassword = secret("TANDEM_KEYSTORE_PASSWORD")
                keyAlias = secret("TANDEM_KEY_ALIAS")
                keyPassword = secret("TANDEM_KEY_PASSWORD") ?: secret("TANDEM_KEYSTORE_PASSWORD")
            }
        }
    }

    buildTypes {
        // Debug builds get their own package id and name, so they install next
        // to the release app (different signing keys can't replace each other)
        // and a test build never removes the working one.
        debug {
            applicationIdSuffix = ".debug"
            versionNameSuffix = "-debug"
        }
        release {
            isMinifyEnabled = false
            signingConfig = when {
                hasReleaseCredentials -> signingConfigs.getByName("release")
                debugRelease -> signingConfigs.getByName("debug")
                else -> null
            }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        viewBinding = true
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.activity:activity-ktx:1.9.3")
    // Material 3 (Material You): dynamic color, cards, buttons, text fields.
    implementation("com.google.android.material:material:1.12.0")
    // Google code scanner: Play-services hosted QR scanner UI, no camera
    // permission needed in this app.
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")
}

// Fail before producing an unsigned or accidentally debug-signed release.
val validateReleaseSigning by tasks.registering {
    doLast {
        if (!hasReleaseCredentials && (!debugRelease || anyReleaseCredentials)) {
            throw GradleException("Release signing requires TANDEM_KEYSTORE, TANDEM_KEYSTORE_PASSWORD and TANDEM_KEY_ALIAS. For local testing only, pass -Ptandem.allowDebugRelease=true.")
        }
    }
}
tasks.matching { it.name == "assembleRelease" || it.name == "bundleRelease" || it.name == "packageRelease" }.configureEach {
    dependsOn(validateReleaseSigning)
}
