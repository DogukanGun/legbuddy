package com.leximap.app.ui.screens.vault

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.domain.model.Jurisdiction
import com.leximap.app.ui.components.GlassCard
import com.leximap.app.ui.components.LexiTopBar
import com.leximap.app.ui.components.NeuButton
import com.leximap.app.ui.theme.*

@Composable
fun VaultScreen(
    onBack: () -> Unit,
    viewModel: VaultViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var search by remember { mutableStateOf("") }

    Column(Modifier.fillMaxSize().background(Background)) {
        LexiTopBar(title = "Secure Vault", onBack = onBack)
        HorizontalDivider(color = OutlineVariant, thickness = 1.dp)

        // Search bar
        OutlinedTextField(
            value = search,
            onValueChange = { search = it },
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            placeholder = { Text("Search documents…", color = OnSurfaceVariant, style = MaterialTheme.typography.labelLarge) },
            leadingIcon = { Icon(Icons.Filled.Search, null, tint = OnSurfaceVariant) },
            colors = OutlinedTextFieldDefaults.colors(
                focusedBorderColor   = Secondary,
                unfocusedBorderColor = OutlineVariant,
                cursorColor          = Secondary,
                focusedTextColor     = OnSurface,
                unfocusedTextColor   = OnSurface,
            ),
            shape = RoundedCornerShape(0.dp),
            singleLine = true,
        )

        when (val s = state) {
            VaultUiState.Loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Secondary)
            }
            is VaultUiState.Error -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text(s.message, color = Error, style = MaterialTheme.typography.bodyMedium)
                    NeuButton(onClick = { viewModel.load() }) {
                        Text("RETRY", style = MaterialTheme.typography.labelSmall, color = OnSecondary)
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
                    LazyVerticalGrid(
                        columns = GridCells.Fixed(2),
                        contentPadding = PaddingValues(16.dp),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        items(filtered) { j -> JurisdictionCard(j, onDelete = { viewModel.delete(j.id) }) }
                    }
                }
            }
        }
    }
}

@Composable
private fun JurisdictionCard(jurisdiction: Jurisdiction, onDelete: () -> Unit) {
    var showConfirm by remember { mutableStateOf(false) }
    GlassCard(Modifier.fillMaxWidth()) {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Filled.Folder, null, tint = Secondary, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(8.dp))
                Text(jurisdiction.name, style = MaterialTheme.typography.bodyMedium, color = OnSurface, modifier = Modifier.weight(1f))
            }
            jurisdiction.description?.let {
                Text(it, style = MaterialTheme.typography.bodySmall, color = OnSurfaceVariant, maxLines = 2)
            }
            jurisdiction.createdAt?.let {
                Text(it.take(10), style = MaterialTheme.typography.labelLarge, color = OnSurfaceVariant)
            }
            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
                IconButton(onClick = { showConfirm = true }, modifier = Modifier.size(32.dp)) {
                    Icon(Icons.Filled.Delete, null, tint = Error, modifier = Modifier.size(18.dp))
                }
            }
        }
    }
    if (showConfirm) {
        AlertDialog(
            onDismissRequest = { showConfirm = false },
            containerColor = SurfaceContainerHigh,
            title = { Text("Delete ${jurisdiction.name}?", color = OnSurface) },
            text  = { Text("This cannot be undone.", color = OnSurfaceVariant) },
            confirmButton = {
                NeuButton(onClick = { onDelete(); showConfirm = false }, shadowColor = com.leximap.app.ui.theme.NeuShadowRed, background = ErrorContainer) {
                    Text("DELETE", style = MaterialTheme.typography.labelSmall, color = Error)
                }
            },
            dismissButton = {
                TextButton(onClick = { showConfirm = false }) {
                    Text("CANCEL", color = OnSurfaceVariant, style = MaterialTheme.typography.labelSmall)
                }
            },
        )
    }
}
