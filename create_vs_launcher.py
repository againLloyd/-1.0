from pathlib import Path

root = Path("VintageLauncher")

files = {
    "settings.gradle.kts": r'''pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "VintageLauncher"
include(":app")
''',

    "build.gradle.kts": r'''plugins {
    id("com.android.application") version "8.2.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.22" apply false
}
''',

    "gradle.properties": r'''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
''',

    "gradle/wrapper/gradle-wrapper.properties": r'''distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-8.5-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
''',

    ".github/workflows/build.yml": r'''name: Build APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: 17

      - name: Setup Android SDK
        uses: android-actions/setup-android@v3

      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: 8.5

      - name: Build Debug APK
        run: gradle assembleDebug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: vs-launcher-debug
          path: app/build/outputs/apk/debug/*.apk
''',

    "README.md": r'''# 复古物语启动器（Vintage Story Launcher）

一个扫描 Download 目录中 APK 的 Android 启动器，用于快速安装/启动《复古物语》安卓移植版。

## 构建方式

### 方式一：GitHub Actions（推荐）
1. 把整个文件夹推到 GitHub 仓库
2. 进入 Actions 标签，等待构建完成
3. 下载 Artifacts 中的 `vs-launcher-debug.zip`，解压得到 APK

### 方式二：Android Studio
1. 用 Android Studio 打开本文件夹
2. 首次打开会自动生成 gradle wrapper
3. Build → Build Bundle(s)/APK(s) → Build APK(s)

## 首次使用
1. 打开应用，点击“授予存储权限”，在系统设置中开启“所有文件访问权限”
2. 把《复古物语》移植版 APK 放进手机的 Download 目录
3. 回到启动器，列表自动刷新，点击条目即可安装或启动
''',

    "app/build.gradle.kts": r'''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.example.vslauncher"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.example.vslauncher"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0"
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
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.11.0")
    implementation("androidx.recyclerview:recyclerview:1.3.2")
}
''',

    "app/proguard-rules.pro": r'''# 保持默认即可，当前未启用混淆
''',

    "app/src/main/AndroidManifest.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"
        android:maxSdkVersion="32" />
    <uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE"
        tools:ignore="ScopedStorage" />
    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />

    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@drawable/ic_launcher"
        android:requestLegacyExternalStorage="true"
        android:supportsRtl="true"
        android:theme="@style/Theme.VSLauncher">

        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="${applicationId}.fileprovider"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data
                android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/file_paths" />
        </provider>
    </application>
</manifest>
''',

    "app/src/main/java/com/example/vslauncher/ApkItem.kt": r'''package com.example.vslauncher

import android.graphics.drawable.Drawable
import java.io.File

data class ApkItem(
    val file: File,
    val name: String,
    val packageName: String,
    val icon: Drawable
)
''',

    "app/src/main/java/com/example/vslauncher/ApkAdapter.kt": r'''package com.example.vslauncher

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

class ApkAdapter(
    private val items: List<ApkItem>,
    private val onClick: (ApkItem) -> Unit
) : RecyclerView.Adapter<ApkAdapter.ViewHolder>() {

    class ViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val icon: ImageView = view.findViewById(R.id.icon)
        val name: TextView = view.findViewById(R.id.name)
        val packageName: TextView = view.findViewById(R.id.packageName)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_apk, parent, false)
        return ViewHolder(view)
    }

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        val item = items[position]
        holder.icon.setImageDrawable(item.icon)
        holder.name.text = item.name
        holder.packageName.text = item.packageName
        holder.itemView.setOnClickListener { onClick(item) }
    }

    override fun getItemCount() = items.size
}
''',

    "app/src/main/java/com/example/vslauncher/MainActivity.kt": r'''package com.example.vslauncher

import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.drawable.Drawable
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.Settings
import android.view.View
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import java.io.File

class MainActivity : AppCompatActivity() {

    private lateinit var recyclerView: RecyclerView
    private lateinit var emptyView: TextView
    private lateinit var permissionButton: Button
    private lateinit var adapter: ApkAdapter
    private val apkList = mutableListOf<ApkItem>()

    private val permissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) loadApks() else showPermissionHint()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        recyclerView = findViewById(R.id.recyclerView)
        emptyView = findViewById(R.id.emptyView)
        permissionButton = findViewById(R.id.permissionButton)

        adapter = ApkAdapter(apkList) { item -> onApkClick(item) }
        recyclerView.layoutManager = LinearLayoutManager(this)
        recyclerView.adapter = adapter

        permissionButton.setOnClickListener { requestPermission() }

        if (hasPermission()) loadApks() else showPermissionHint()
    }

    override fun onResume() {
        super.onResume()
        if (hasPermission()) {
            permissionButton.visibility = View.GONE
            loadApks()
        }
    }

    private fun hasPermission(): Boolean {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            Environment.isExternalStorageManager()
        } else {
            checkSelfPermission(android.Manifest.permission.READ_EXTERNAL_STORAGE) ==
                PackageManager.PERMISSION_GRANTED
        }
    }

    private fun requestPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            try {
                startActivity(
                    Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
                        .setData(Uri.parse("package:$packageName"))
                )
            } catch (e: Exception) {
                startActivity(Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION))
            }
        } else {
            permissionLauncher.launch(android.Manifest.permission.READ_EXTERNAL_STORAGE)
        }
    }

    private fun showPermissionHint() {
        permissionButton.visibility = View.VISIBLE
        emptyView.text = "需要存储权限才能扫描 Download 目录中的 APK"
        emptyView.visibility = View.VISIBLE
    }

    private fun loadApks() {
        emptyView.text = "正在扫描 Download 目录..."
        emptyView.visibility = View.VISIBLE

        Thread {
            val result = mutableListOf<ApkItem>()
            val downloadDir = Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOWNLOADS
            )
            scanDirectory(downloadDir, result)
            result.sortWith(
                compareByDescending<ApkItem> {
                    it.name.contains("vintage", true) || it.name.contains("复古")
                }.thenBy { it.name }
            )
            runOnUiThread {
                apkList.clear()
                apkList.addAll(result)
                adapter.notifyDataSetChanged()
                emptyView.visibility = if (apkList.isEmpty()) View.VISIBLE else View.GONE
                if (apkList.isEmpty()) emptyView.text = "Download 目录下没有找到 APK 文件"
            }
        }.start()
    }

    private fun scanDirectory(dir: File?, out: MutableList<ApkItem>) {
        if (dir == null || !dir.exists() || !dir.isDirectory) return
        val files = dir.listFiles() ?: return
        for (file in files) {
            if (file.isDirectory) {
                scanDirectory(file, out)
            } else if (file.name.endsWith(".apk", ignoreCase = true)) {
                parseApk(file)?.let { out.add(it) }
            }
        }
    }

    private fun parseApk(file: File): ApkItem? {
        return try {
            val pm = packageManager
            val info = pm.getPackageArchiveInfo(file.absolutePath, 0) ?: return null
            val appInfo = info.applicationInfo ?: return null
            appInfo.sourceDir = file.absolutePath
            appInfo.publicSourceDir = file.absolutePath
            val label = pm.getApplicationLabel(appInfo).toString()
            val icon: Drawable = pm.getApplicationIcon(appInfo)
            ApkItem(
                file = file,
                name = label.ifBlank { file.nameWithoutExtension },
                packageName = info.packageName,
                icon = icon
            )
        } catch (e: Exception) {
            null
        }
    }

    private fun onApkClick(item: ApkItem) {
        val pm = packageManager
        val installed = try {
            pm.getPackageInfo(item.packageName, 0)
            true
        } catch (e: Exception) {
            false
        }

        if (installed) {
            val launchIntent = pm.getLaunchIntentForPackage(item.packageName)
            if (launchIntent != null) {
                startActivity(launchIntent)
            } else {
                Toast.makeText(this, "该应用没有可启动的入口", Toast.LENGTH_SHORT).show()
            }
        } else {
            installApk(item.file)
        }
    }

    private fun installApk(file: File) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O &&
            !packageManager.canRequestPackageInstalls()) {
            Toast.makeText(this, "请先允许安装未知来源应用", Toast.LENGTH_LONG).show()
            startActivity(
                Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES)
                    .setData(Uri.parse("package:$packageName"))
            )
            return
        }
        try {
            val uri = FileProvider.getUriForFile(this, "$packageName.fileprovider", file)
            val intent = Intent(Intent.ACTION_VIEW).apply {
                setDataAndType(uri, "application/vnd.android.package-archive")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            startActivity(intent)
        } catch (e: Exception) {
            Toast.makeText(this, "安装失败: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }
}
''',

    "app/src/main/res/drawable/ic_launcher.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#6B4F2C"
        android:pathData="M0,0h108v108h-108z"/>
    <path
        android:fillColor="#F5E6C8"
        android:pathData="M24,24h60v60h-60z"/>
    <path
        android:fillColor="#6B4F2C"
        android:pathData="M42,42h24v24h-24z"/>
</vector>
''',

    "app/src/main/res/layout/activity_main.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:padding="16dp">

    <TextView
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="复古物语启动器"
        android:textSize="20sp"
        android:textStyle="bold"
        android:paddingBottom="12dp"/>

    <Button
        android:id="@+id/permissionButton"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="授予存储权限"
        android:visibility="gone"/>

    <TextView
        android:id="@+id/emptyView"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center"
        android:padding="24dp"
        android:text="正在扫描..."/>

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/recyclerView"
        android:layout_width="match_parent"
        android:layout_height="match_parent"/>
</LinearLayout>
''',

    "app/src/main/res/layout/item_apk.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:padding="12dp"
    android:background="?attr/selectableItemBackground">

    <ImageView
        android:id="@+id/icon"
        android:layout_width="48dp"
        android:layout_height="48dp"/>

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical"
        android:paddingStart="12dp">

        <TextView
            android:id="@+id/name"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textSize="16sp"
            android:textStyle="bold"/>

        <TextView
            android:id="@+id/packageName"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textSize="12sp"
            android:textColor="?android:attr/textColorSecondary"/>
    </LinearLayout>
</LinearLayout>
''',

    "app/src/main/res/values/strings.xml": r'''<resources>
    <string name="app_name">复古物语启动器</string>
</resources>
''',

    "app/src/main/res/values/themes.xml": r'''<resources>
    <style name="Theme.VSLauncher" parent="Theme.Material3.DayNight.NoActionBar"/>
</resources>
''',

    "app/src/main/res/xml/file_paths.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<paths>
    <external-path name="external_files" path="." />
</paths>
'''
}

for rel_path, content in files.items():
    path = root / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

print(f"已生成项目文件夹：{root.resolve()}")
print("文件数量：", len(files))
print("注意：gradle-wrapper.jar 是二进制文件，未包含；Actions 方案不需要它。")