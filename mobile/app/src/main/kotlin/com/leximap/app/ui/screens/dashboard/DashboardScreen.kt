package com.leximap.app.ui.screens.dashboard

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.domain.model.Alert
import com.leximap.app.domain.model.Jurisdiction
import com.leximap.app.domain.model.RiskLevel
import com.leximap.app.ui.components.*
import com.leximap.app.ui.theme.*

@Composable
fun DashboardScreen(
    onOpenChat: (String) -> Unit,
    viewModel: DashboardViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var showCreateDialog by remember { mutableStateOf(false) }

    Box(
        Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(BgGradientTop, BgGradientBottom)
                )
            )
    ) {
        Column(Modifier.fillMaxSize()) {
            LexiTopBar(
                title = "Alerts",
                actions = {
                    IconButton(onClick = { viewModel.load() }) {
                        Icon(Icons.Filled.Refresh, null, tint = OnSurfaceVariant)
                    }
                },
            )

            when (val s = state) {
                DashboardUiState.Loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Secondary)
                }
                is DashboardUiState.Error -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(s.message, color = Error, style = MaterialTheme.typography.bodyMedium)
                        Spacer(Modifier.height(12.dp))
                        Button(
                            onClick = { viewModel.load() },
                            colors = ButtonDefaults.buttonColors(containerColor = ButtonFill, contentColor = ButtonText),
                            shape = ButtonShape,
                        ) {
                            Text("RETRY", style = MaterialTheme.typography.labelSmall)
                        }
                    }
                }
                is DashboardUiState.Success -> LazyColumn(
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    items(s.alerts.take(2)) { alert ->
                        AlertCard(alert)
                    }

                    item {
                        Spacer(Modifier.height(24.dp))
                    }
                }
            }
        }
    }

    if (showCreateDialog) {
        CreateJurisdictionDialog(
            onConfirm = { name ->
                viewModel.createJurisdiction(name)
                showCreateDialog = false
            },
            onDismiss = { showCreateDialog = false },
        )
    }
}

@Composable
private fun AlertCard(alert: Alert) {
    val daysLeft = 14
    val statusBadge = if (alert.riskLevel == RiskLevel.HIGH) "CRITICAL" else "PENDING"
    val badgeColor = if (alert.riskLevel == RiskLevel.HIGH) Error else Tertiary
    val borderColor = if (alert.riskLevel == RiskLevel.HIGH) Error else Tertiary
    val buttonLabel = if (alert.riskLevel == RiskLevel.HIGH) "REVIEW CLAUSE" else "AUDIT ASSETS"

    GlassCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp)) {
            Box(Modifier.fillMaxWidth()) {
                Box(
                    Modifier
                        .width(3.dp)
                        .height(80.dp)
                        .background(borderColor)
                        .align(Alignment.TopStart)
                )
                Column(Modifier.padding(start = 12.dp)) {
                    Text(
                        alert.title,
                        style = MaterialTheme.typography.headlineSmall,
                        color = borderColor,
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        alert.description,
                        style = MaterialTheme.typography.bodyMedium,
                        color = OnSurfaceVariant,
                    )
                    Spacer(Modifier.height(12.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            "T-$daysLeft DAYS",
                            style = MaterialTheme.typography.labelSmall,
                            color = OnSurfaceVariant,
                        )
                    }
                }
                Box(
                    Modifier
                        .background(badgeColor)
                        .padding(8.dp, 4.dp)
                        .align(Alignment.TopEnd)
                ) {
                    Text(
                        statusBadge,
                        style = MaterialTheme.typography.labelSmall,
                        color = OnError,
                    )
                }
            }
            Spacer(Modifier.height(12.dp))
            Button(
                onClick = {},
                modifier = Modifier
                    .fillMaxWidth()
                    .height(40.dp),
                colors = ButtonDefaults.buttonColors(containerColor = ButtonFill, contentColor = ButtonText),
                shape = ButtonShape,
            ) {
                Text(
                    buttonLabel,
                    style = MaterialTheme.typography.labelSmall,
                )
            }
        }
    }
}

@Composable
private fun CreateJurisdictionDialog(onConfirm: (String) -> Unit, onDismiss: () -> Unit) {
    var name by remember { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = SurfaceContainerHigh,
        title = { Text("New Jurisdiction", color = OnSurface) },
        text = {
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                placeholder = { Text("e.g. EU GDPR", color = OnSurfaceVariant) },
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = Secondary,
                    unfocusedBorderColor = OutlineVariant,
                    cursorColor = Secondary,
                    focusedTextColor = OnSurface,
                    unfocusedTextColor = OnSurface,
                ),
            )
        },
        confirmButton = {
            Button(
                onClick = { if (name.isNotBlank()) onConfirm(name.trim()) },
                colors = ButtonDefaults.buttonColors(containerColor = ButtonFill, contentColor = ButtonText),
                shape = ButtonShape,
            ) {
                Text("CREATE", style = MaterialTheme.typography.labelSmall)
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("CANCEL", color = OnSurfaceVariant, style = MaterialTheme.typography.labelSmall)
            }
        },
    )
}
