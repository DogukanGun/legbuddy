package com.leximap.app.ui.screens.vault

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Description
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.ExitToApp
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.domain.model.Jurisdiction
import com.leximap.app.ui.components.GlassCard
import com.leximap.app.ui.components.LexiTopBar
import com.leximap.app.ui.theme.*

@Composable
fun VaultScreen(
    onBack: () -> Unit,
    onLogout: () -> Unit = {},
    viewModel: VaultViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var search by remember { mutableStateOf("") }

    LaunchedEffect(Unit) {
        viewModel.logoutEvent.collect { onLogout() }
    }

    Column(
        Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(BgGradientTop, BgGradientBottom)
                )
            )
    ) {
        LexiTopBar(
            title = "Vault",
            onBack = onBack,
            actions = {
                IconButton(onClick = { viewModel.logout() }) {
                    Icon(Icons.Default.ExitToApp, null, tint = OnSurfaceVariant)
                }
            },
        )

        OutlinedTextField(
            value = search,
            onValueChange = { search = it },
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            placeholder = { Text("Search…", color = OnSurfaceVariant) },
            leadingIcon = { Icon(Icons.Filled.Search, null, tint = OnSurfaceVariant) },
            colors = OutlinedTextFieldDefaults.colors(
                focusedBorderColor = Secondary,
                unfocusedBorderColor = OutlineVariant,
                cursorColor = Secondary,
                focusedTextColor = OnSurface,
                unfocusedTextColor = OnSurface,
            ),
            shape = InputShape,
            singleLine = true,
        )

        when (val s = state) {
            VaultUiState.Loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Secondary)
            }
            is VaultUiState.Error -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text(s.message, color = Error, style = MaterialTheme.typography.bodyMedium)
                    Button(
                        onClick = { viewModel.load() },
                        colors = ButtonDefaults.buttonColors(containerColor = ButtonFill, contentColor = ButtonText),
                        shape = ButtonShape,
                    ) {
                        Text("Retry", style = MaterialTheme.typography.labelSmall)
                    }
                }
            }
            is VaultUiState.Success -> {
                val filtered = s.jurisdictions.filter { it.name.contains(search, ignoreCase = true) }
                if (filtered.isEmpty()) {
                    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        Text("No jurisdictions found", color = OnSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
                    }
                } else {
                    LazyColumn(
                        contentPadding = PaddingValues(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        items(filtered) { j ->
                            JurisdictionFolder(
                                jurisdiction = j,
                                onDelete = { viewModel.delete(j.id) },
                            )
                        }
                        item {
                            Spacer(Modifier.height(48.dp))
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun JurisdictionFolder(
    jurisdiction: Jurisdiction,
    onDelete: () -> Unit,
) {
    var isExpanded by remember { mutableStateOf(false) }
    var showConfirm by remember { mutableStateOf(false) }

    GlassCard(Modifier.fillMaxWidth()) {
        Column {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { isExpanded = !isExpanded }
                    .padding(16.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Icon(
                    Icons.Filled.Folder,
                    null,
                    tint = Secondary,
                    modifier = Modifier.size(24.dp),
                )
                Column(Modifier.weight(1f)) {
                    Text(
                        jurisdiction.name,
                        style = MaterialTheme.typography.bodyMedium,
                        color = OnSurface,
                    )
                    jurisdiction.createdAt?.let {
                        Text(
                            "Created ${it.take(10)}",
                            style = MaterialTheme.typography.labelSmall,
                            color = OnSurfaceVariant,
                        )
                    }
                }
                Icon(
                    if (isExpanded) Icons.Filled.ExpandMore else Icons.Filled.ChevronRight,
                    null,
                    tint = Secondary,
                    modifier = Modifier.size(24.dp),
                )
                IconButton(
                    onClick = { showConfirm = true },
                    modifier = Modifier.size(32.dp),
                ) {
                    Icon(Icons.Filled.Delete, null, tint = Error, modifier = Modifier.size(18.dp))
                }
            }

            if (isExpanded) {
                Divider(color = Secondary.copy(alpha = 0.2f), thickness = 1.dp)
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 16.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        "No documents uploaded",
                        style = MaterialTheme.typography.labelSmall,
                        color = OnSurfaceVariant,
                    )
                }
                Spacer(Modifier.height(8.dp))
            }
        }
    }

    if (showConfirm) {
        AlertDialog(
            onDismissRequest = { showConfirm = false },
            containerColor = SurfaceContainerHigh,
            title = { Text("Delete \"${jurisdiction.name}\"?", color = OnSurface) },
            text = { Text("This cannot be undone.", color = OnSurfaceVariant) },
            confirmButton = {
                Button(
                    onClick = { onDelete(); showConfirm = false },
                    colors = ButtonDefaults.buttonColors(containerColor = Error, contentColor = ButtonText),
                    shape = ButtonShape,
                ) {
                    Text("Delete", style = MaterialTheme.typography.labelSmall)
                }
            },
            dismissButton = {
                TextButton(onClick = { showConfirm = false }) {
                    Text("Cancel", color = OnSurfaceVariant, style = MaterialTheme.typography.labelSmall)
                }
            },
        )
    }
}
