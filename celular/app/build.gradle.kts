import java.util.Properties
plugins { id("com.android.application"); id("org.jetbrains.kotlin.android"); id("org.jetbrains.kotlin.plugin.compose") }
val firma = Properties().apply { rootProject.file("firma/firma.properties").takeIf { it.exists() }?.inputStream()?.use { load(it) } }
android {
    namespace = "org.frecuencia.onda"
    compileSdk = 36
    defaultConfig { applicationId = "org.frecuencia.onda"; minSdk = 29; targetSdk = 36; versionCode = 20; versionName = "0.20" }
    signingConfigs {
        if (firma.isNotEmpty()) create("onda") {
            storeFile = rootProject.file("firma/onda.p12"); storeType = "PKCS12"
            storePassword = firma.getProperty("clave"); keyAlias = "onda"; keyPassword = firma.getProperty("clave")
        }
    }
    buildTypes { release { isMinifyEnabled = true; isShrinkResources = true; proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt")); signingConfig = signingConfigs.findByName("onda") } }
    buildFeatures { compose = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlin { compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) } }
    androidResources { noCompress += "mp4" }
    testOptions { unitTests { isIncludeAndroidResources = true; all {
        it.systemProperty("robolectric.dependency.repo.url", "https://maven-central.storage-download.googleapis.com/maven2")
        it.systemProperty("robolectric.pixelCopyRenderMode", "hardware"); it.maxHeapSize = "2500m"; it.testLogging { exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL }
    } } }
}
dependencies {
    implementation(platform("androidx.compose:compose-bom:2025.06.01"))
    implementation("androidx.compose.ui:ui"); implementation("androidx.compose.foundation:foundation"); implementation("androidx.compose.animation:animation")
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("androidx.core:core-ktx:1.16.0")
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")   // lee códigos sin pedir la cámara
    implementation("androidx.fragment:fragment:1.8.8")   // el lector trae uno viejo que falla al pedir permisos
    testImplementation("junit:junit:4.13.2"); testImplementation("org.robolectric:robolectric:4.15.1")
    testImplementation("androidx.test:core:1.6.1"); testImplementation(platform("androidx.compose:compose-bom:2025.06.01")); testImplementation("androidx.compose.ui:ui-test-junit4"); debugImplementation("androidx.compose.ui:ui-test-manifest")
}
