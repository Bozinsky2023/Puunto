plugins {
    id("com.android.application")
}

android {
    namespace = "com.puunto.watchface"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.puunto.watchface"
        minSdk = 33          // Wear OS 4
        targetSdk = 33
        versionCode = 16
        versionName = "1.0.15"
    }

    signingConfigs {
        create("release") {
            val ks = System.getenv("PUUNTO_KEYSTORE_FILE") ?: "release.p12"
            storeFile = file(ks)
            storeType = "PKCS12"
            storePassword = System.getenv("PUUNTO_KEYSTORE_PASSWORD")
            keyAlias = System.getenv("PUUNTO_KEY_ALIAS") ?: "puunto"
            keyPassword = System.getenv("PUUNTO_KEYSTORE_PASSWORD")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = if (!System.getenv("PUUNTO_KEYSTORE_PASSWORD").isNullOrEmpty())
                signingConfigs.getByName("release") else signingConfigs.getByName("debug")
        }
    }
}
