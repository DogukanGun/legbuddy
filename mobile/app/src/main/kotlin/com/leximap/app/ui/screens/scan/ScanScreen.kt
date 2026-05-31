package com.leximap.app.ui.screens.scan

import android.Manifest
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.ImageProxy
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.google.accompanist.permissions.ExperimentalPermissionsApi
import com.google.accompanist.permissions.isGranted
import com.google.accompanist.permissions.rememberPermissionState
import com.leximap.app.ui.components.LexiTopBar
import com.leximap.app.ui.components.NeuButton
import com.leximap.app.ui.components.SectionHeader
import com.leximap.app.ui.theme.*
import java.nio.ByteBuffer
import java.util.concurrent.Executor

@OptIn(ExperimentalPermissionsApi::class)
@Composable
fun ScanScreen(
    onAnalysisReady: (String, String) -> Unit,
    viewModel: ScanViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    val jurisdictions by viewModel.jurisdictions.collectAsStateWithLifecycle()
    val cameraPermission = rememberPermissionState(Manifest.permission.CAMERA)

    LaunchedEffect(state) {
        if (state is ScanUiState.Done) {
            val done = state as ScanUiState.Done
            onAnalysisReady(done.jurisdictionId, done.ingestId)
            viewModel.reset()
        }
    }

    Column(
        Modifier
            .fillMaxSize()
            .background(Background),
    ) {

        if (!cameraPermission.status.isGranted) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    Text("Camera permission required", color = OnSurface, style = MaterialTheme.typography.bodyMedium)
                    NeuButton(onClick = { cameraPermission.launchPermissionRequest() }) {
                        Text("GRANT PERMISSION", style = MaterialTheme.typography.labelSmall, color = OnSecondary)
                    }
                }
            }
            return@Column
        }

        var imageCaptureRef by remember { mutableStateOf<ImageCapture?>(null) }
        val context = LocalContext.current
        val lifecycleOwner = LocalLifecycleOwner.current

        Box(Modifier.fillMaxSize().weight(1f)) {
            AndroidView(
                factory = { ctx ->
                    val previewView = PreviewView(ctx)
                    val cameraProviderFuture = ProcessCameraProvider.getInstance(ctx)
                    cameraProviderFuture.addListener({
                        val cameraProvider = cameraProviderFuture.get()
                        val preview = Preview.Builder().build().also {
                            it.setSurfaceProvider(previewView.surfaceProvider)
                        }
                        val imageCapture = ImageCapture.Builder()
                            .setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY)
                            .build()
                        imageCaptureRef = imageCapture
                        cameraProvider.unbindAll()
                        cameraProvider.bindToLifecycle(lifecycleOwner, CameraSelector.DEFAULT_BACK_CAMERA, preview, imageCapture)
                    }, ContextCompat.getMainExecutor(ctx))
                    previewView
                },
                modifier = Modifier.fillMaxSize(),
            )
            LexiTopBar(title = "Scan Document", onBack = {})
            ScanOverlay(Modifier.fillMaxSize())
            AutoDetectPill(Modifier.align(Alignment.BottomCenter).padding(bottom = 96.dp))
            if (state is ScanUiState.Processing) {
                FloatingEntityCard(
                    "PARTIES", "Master Lease", Tertiary,
                    Modifier.align(Alignment.TopStart).offset(16.dp, 80.dp)
                )
                FloatingEntityCard(
                    "LIABILITY", "$15M USD", Secondary,
                    Modifier.align(Alignment.TopEnd).offset(-16.dp, 120.dp)
                )
                FloatingEntityCard(
                    "DEADLINE", "Net 30 Days", Error,
                    Modifier.align(Alignment.BottomStart).offset(16.dp, -96.dp)
                )
            }
        }

        Column(
            Modifier
                .fillMaxWidth()
                .background(SurfaceContainerLow)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            if (jurisdictions.isNotEmpty()) {
                SectionHeader("Select Jurisdiction")
                var expanded by remember { mutableStateOf(false) }
                val selected = jurisdictions.firstOrNull { it.id == viewModel.selectedJurisdictionId }
                Box {
                    OutlinedButton(
                        onClick = { expanded = true },
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = OnSurface),
                        border = androidx.compose.foundation.BorderStroke(1.dp, OutlineVariant),
                    ) {
                        Text(selected?.name ?: "Select…", style = MaterialTheme.typography.bodyMedium)
                    }
                    DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }, containerColor = SurfaceContainerHigh) {
                        jurisdictions.forEach { j ->
                            DropdownMenuItem(
                                text = { Text(j.name, color = OnSurface) },
                                onClick = { viewModel.selectedJurisdictionId = j.id; expanded = false },
                            )
                        }
                    }
                }
            }

            when (val s = state) {
                is ScanUiState.Processing -> {
                    Text("Processing: ${s.filename}", color = OnSurfaceVariant, style = MaterialTheme.typography.bodySmall)
                    LinearProgressIndicator(
                        progress = { s.progress },
                        modifier = Modifier.fillMaxWidth(),
                        color = Secondary,
                        trackColor = OutlineVariant,
                    )
                }
                is ScanUiState.Uploading -> {
                    Text("Uploading…", color = Secondary, style = MaterialTheme.typography.bodySmall)
                    LinearProgressIndicator(modifier = Modifier.fillMaxWidth(), color = Secondary, trackColor = OutlineVariant)
                }
                is ScanUiState.Error -> Text(s.message, color = Error, style = MaterialTheme.typography.bodySmall)
                else -> Unit
            }

            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                val executor: Executor = ContextCompat.getMainExecutor(context)
                IconButton(
                    onClick = {
                        val capture = imageCaptureRef ?: return@IconButton
                        viewModel.uiState.value.let { if (it is ScanUiState.Uploading || it is ScanUiState.Processing) return@IconButton }
                        capture.takePicture(executor, object : ImageCapture.OnImageCapturedCallback() {
                            override fun onCaptureSuccess(image: ImageProxy) {
                                val buffer: ByteBuffer = image.planes[0].buffer
                                val bytes = ByteArray(buffer.remaining())
                                buffer.get(bytes)
                                image.close()
                                viewModel.onImageCaptured(bytes, "scan_${System.currentTimeMillis()}.jpg")
                            }
                            override fun onError(exception: ImageCaptureException) {
                                // error handled in VM
                            }
                        })
                    },
                    modifier = Modifier
                        .size(72.dp)
                        .border(2.dp, Secondary, CircleShape)
                        .background(SecondaryContainer, CircleShape),
                ) {
                    Icon(Icons.Filled.CameraAlt, null, tint = OnSurface, modifier = Modifier.size(32.dp))
                }
            }
        }
    }
}

@Composable
private fun ScanOverlay(modifier: Modifier = Modifier) {
    val transition = rememberInfiniteTransition(label = "scan")
    val scanY by transition.animateFloat(
        initialValue = 0f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(2000), RepeatMode.Restart),
        label = "scanY",
    )
    Canvas(modifier) {
        val cornerLen = 40.dp.toPx()
        val stroke = Stroke(width = 2.dp.toPx(), cap = StrokeCap.Square)
        val inset = 48.dp.toPx()
        val left = inset; val top = inset
        val right = size.width - inset; val bottom = size.height - inset
        val c = Secondary.value.toLong().let { Color(it or 0xFF000000) }

        // Top-left
        drawLine(c, Offset(left, top), Offset(left + cornerLen, top), strokeWidth = stroke.width)
        drawLine(c, Offset(left, top), Offset(left, top + cornerLen), strokeWidth = stroke.width)
        // Top-right
        drawLine(c, Offset(right, top), Offset(right - cornerLen, top), strokeWidth = stroke.width)
        drawLine(c, Offset(right, top), Offset(right, top + cornerLen), strokeWidth = stroke.width)
        // Bottom-left
        drawLine(c, Offset(left, bottom), Offset(left + cornerLen, bottom), strokeWidth = stroke.width)
        drawLine(c, Offset(left, bottom), Offset(left, bottom - cornerLen), strokeWidth = stroke.width)
        // Bottom-right
        drawLine(c, Offset(right, bottom), Offset(right - cornerLen, bottom), strokeWidth = stroke.width)
        drawLine(c, Offset(right, bottom), Offset(right, bottom - cornerLen), strokeWidth = stroke.width)

        // Animated scan line
        val lineY = top + (bottom - top) * scanY
        drawLine(c, Offset(left, lineY), Offset(right, lineY), strokeWidth = 2.dp.toPx())
    }
}

@Composable
private fun AutoDetectPill(modifier: Modifier = Modifier) {
    val transition = rememberInfiniteTransition(label = "dot")
    val dotAlpha by transition.animateFloat(
        initialValue = 0.3f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(800), RepeatMode.Reverse),
        label = "dotAlpha",
    )
    Box(
        modifier
            .background(SurfaceContainer.copy(alpha = 0.7f), RoundedCornerShape(50.dp))
            .padding(12.dp, 6.dp),
        contentAlignment = Alignment.Center,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            Box(
                Modifier
                    .size(8.dp)
                    .background(Tertiary, CircleShape)
                    .alpha(dotAlpha)
            )
            Text("AUTO-DETECT ACTIVE", style = MaterialTheme.typography.labelSmall, color = OnSurfaceVariant, fontFamily = FontFamily.Monospace)
        }
    }
}

@Composable
private fun FloatingEntityCard(label: String, value: String, tint: Color, modifier: Modifier = Modifier) {
    Box(
        modifier
            .background(SurfaceContainer.copy(alpha = 0.8f), RoundedCornerShape(8.dp))
            .border(1.dp, Outline.copy(alpha = 0.3f), RoundedCornerShape(8.dp))
            .padding(8.dp),
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(label, style = MaterialTheme.typography.labelSmall, color = tint, fontSize = MaterialTheme.typography.labelSmall.fontSize * 0.8f)
            Text(value, style = MaterialTheme.typography.bodySmall, color = OnSurface, fontFamily = FontFamily.Monospace)
        }
    }
}
