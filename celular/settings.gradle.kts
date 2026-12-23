val espejo = "https://maven-central.storage-download.googleapis.com/maven2/"
pluginManagement {
    repositories { google(); maven("https://maven-central.storage-download.googleapis.com/maven2/"); gradlePluginPortal() }
}
dependencyResolutionManagement { repositories { google(); maven(espejo) } }
rootProject.name = "Onda"
include(":app")
