package com.leximap.app.ui.screens.dashboard

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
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
    onOpenVault: () -> Unit,
    onOpenChat: (String) -> Unit,
    viewModel: DashboardViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var showCreateDialog by remember { mutableStateOf(false) }

    Box(Modifier.fillMaxSize().background(Background)) {
        Column(Modifier.fillMaxSize()) {
            LexiTopBar(
                title = "Legal Pulse",
                actions = {
                    IconButton(onClick = { viewModel.load() }) {
                        Icon(Icons.Filled.Refresh, null, tint = OnSurfaceVariant)
                    }
                    IconButton(onClick = onOpenVault) {
                        Icon(Icons.Filled.FolderOpen, null, tint = OnSurfaceVariant)
                    }
                },
            )
            HorizontalDivider(color = OutlineVariant, thickness = 1.dp)

            when (val s = state) {
                DashboardUiState.Loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Secondary)
                }
                is DashboardUiState.Error -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(s.message, color = Error, style = MaterialTheme.typography.bodyMedium)
                        Spacer(Modifier.height(12.dp))
                        NeuButton(onClick = { viewModel.load() }) {
                            Text("RETRY", style = MaterialTheme.typography.labelSmall, color = OnSecondary)
                        }
                    }
                }
                is DashboardUiState.Success -> LazyColumn(
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                ) {
                    item {
                        SectionHeader("Alerts")
                        Spacer(Modifier.height(8.dp))
                    }
                    items(s.alerts) { alert -> AlertCard(alert) }

                    item {
                        Spacer(Modifier.height(8.dp))
                        Row(
                            Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            SectionHeader("Jurisdictions")
                            IconButton(onClick = { showCreateDialog = true }) {
                                Icon(Icons.Filled.Add, null, tint = Secondary)
                            }
                        }
                        Spacer(Modifier.height(8.dp))
                        Row(
                            Modifier.horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            s.jurisdictions.forEach { j ->
                                JurisdictionNode(j, onClick = { onOpenChat(j.id) })
                            }
                            if (s.jurisdictions.isEmpty()) {
                                Text(
                                    "No jurisdictions yet. Tap + to add one.",
                                    color = OnSurfaceVariant,
                                    style = MaterialTheme.typography.bodySmall,
                                )
                            }
                        }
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
    GlassCard(Modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier
                    .width(3.dp)
                    .height(48.dp)
                    .background(
                        when (alert.riskLevel) {
                            RiskLevel.HIGH   -> Error
                            RiskLevel.MEDIUM -> RiskMedium
                            RiskLevel.LOW    -> Tertiary
                        }
                    )
            )
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(alert.title, style = MaterialTheme.typography.bodyMedium, color = OnSurface)
                Text(alert.description, style = MaterialTheme.typography.bodySmall, color = OnSurfaceVariant)
            }
            RiskBadge(alert.riskLevel)
        }
    }
}

@Composable
private fun JurisdictionNode(jurisdiction: Jurisdiction, onClick: () -> Unit) {
    StatusNode(strokeColor = Secondary, onClick = onClick) {
        Column {
            Text(jurisdiction.name, style = MaterialTheme.typography.bodyMedium, color = OnSurface)
            if (jurisdiction.description != null) {
                Text(jurisdiction.description, style = MaterialTheme.typography.bodySmall, color = OnSurfaceVariant)
            }
        }
    }
}

@Composable
private fun CreateJurisdictionDialog(onConfirm: (String) -> Unit, onDismiss: () -> Unit) {
    var name by remember { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor   = SurfaceContainerHigh,
        title   = { Text("New Jurisdiction", color = OnSurface) },
        text    = {
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                placeholder = { Text("e.g. EU GDPR", color = OnSurfaceVariant) },
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor   = Secondary,
                    unfocusedBorderColor = OutlineVariant,
                    cursorColor          = Secondary,
                    focusedTextColor     = OnSurface,
                    unfocusedTextColor   = OnSurface,
                ),
            )
        },
        confirmButton = {
            NeuButton(onClick = { if (name.isNotBlank()) onConfirm(name.trim()) }) {
                Text("CREATE", style = MaterialTheme.typography.labelSmall, color = OnSecondary)
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("CANCEL", color = OnSurfaceVariant, style = MaterialTheme.typography.labelSmall)
            }
        },
    )
}
