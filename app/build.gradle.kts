plugins {
    id("com.android.application")
}

android {
    namespace = "com.puntowatch.watchface"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.puntowatch.watchface"
        minSdk = 33          // Wear OS 4
        targetSdk = 33
        versionCode = 6
        versionName = "1.0.5"
    }

    signingConfigs {
        create("release") {
            val ks = System.getenv("PUNTO_KEYSTORE_FILE") ?: "release.p12"
            storeFile = file(ks)
            storeType = "PKCS12"
            storePassword = System.getenv("PUNTO_KEYSTORE_PASSWORD")
            keyAlias = System.getenv("PUNTO_KEY_ALIAS") ?: "punto"
            keyPassword = System.getenv("PUNTO_KEYSTORE_PASSWORD")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = if (!System.getenv("PUNTO_KEYSTORE_PASSWORD").isNullOrEmpty())
                signingConfigs.getByName("release") else signingConfigs.getByName("debug")
        }
    }
}
