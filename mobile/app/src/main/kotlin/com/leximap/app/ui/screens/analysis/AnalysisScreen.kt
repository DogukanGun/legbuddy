package com.leximap.app.ui.screens.analysis

import android.content.Intent
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.ui.draw.drawBehind
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Error
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.domain.model.Clause
import com.leximap.app.domain.model.RiskLevel
import com.leximap.app.ui.components.*
import com.leximap.app.ui.theme.*

@Composable
fun AnalysisScreen(
    jurisdictionId: String,
    ingestId: String,
    onBack: () -> Unit,
    onNavigateToChat: (String) -> Unit = {},
    viewModel: AnalysisViewModel = hiltViewModel(),
) {
    LaunchedEffect(jurisdictionId, ingestId) { viewModel.load(jurisdictionId, ingestId) }

    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var showDocument by remember { mutableStateOf(false) }
    var queryText by remember { mutableStateOf("") }
    val context = LocalContext.current

    Column(Modifier.fillMaxSize().background(Background)) {
        LexiTopBar(
            title = "Document Analysis",
            onBack = onBack,
            actions = {
                (state as? AnalysisUiState.Success)?.let { successState ->
                    PlainEnglishToggle(successState.plainEnglish, { viewModel.togglePlainEnglish() })
                    Spacer(Modifier.width(8.dp))
                    NeuButton(
                        onClick = {
                            val intent = Intent(Intent.ACTION_SEND).apply {
                                type = "text/plain"
                                putExtra(Intent.EXTRA_TEXT, successState.rawText)
                            }
                            context.startActivity(Intent.createChooser(intent, "Export Analysis"))
                        },
                        modifier = Modifier.height(40.dp),
                    ) {
                        Text("EXPORT", style = MaterialTheme.typography.labelSmall, color = OnSecondaryFixed)
                    }
                }
            },
        )
        HorizontalDivider(color = OutlineVariant, thickness = 1.dp)

        when (val s = state) {
            AnalysisUiState.Loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Secondary)
            }
            is AnalysisUiState.Error -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text(s.message, color = Error, style = MaterialTheme.typography.bodyMedium)
            }
            is AnalysisUiState.Success -> Box(Modifier.fillMaxSize()) {
                Column(
                    Modifier
                        .fillMaxSize()
                        .padding(bottom = 72.dp),
                ) {
                    // Citations row
                    if (s.citations.isNotEmpty()) {
                        Row(
                            Modifier
                                .horizontalScroll(rememberScrollState())
                                .padding(horizontal = 16.dp, vertical = 8.dp),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            s.citations.forEachIndexed { i, c ->
                                FactCiteChip(label = "§${i + 1}: ${c.source.take(20)}")
                            }
                        }
                    }

                    // Toggle: clauses vs raw
                    Row(
                        Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        FilterChip(
                            selected = !showDocument,
                            onClick  = { showDocument = false },
                            label    = { Text("ANALYSIS", style = MaterialTheme.typography.labelSmall) },
                            colors   = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = SecondaryContainer,
                                selectedLabelColor     = Secondary,
                                containerColor         = SurfaceContainerHigh,
                                labelColor             = OnSurfaceVariant,
                            ),
                            shape = androidx.compose.foundation.shape.RoundedCornerShape(0.dp),
                            border = FilterChipDefaults.filterChipBorder(
                                enabled = true, selected = !showDocument,
                                borderColor = OutlineVariant, selectedBorderColor = Secondary,
                            ),
                        )
                        FilterChip(
                            selected = showDocument,
                            onClick  = { showDocument = true },
                            label    = { Text("DOCUMENT", style = MaterialTheme.typography.labelSmall) },
                            colors   = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = SecondaryContainer,
                                selectedLabelColor     = Secondary,
                                containerColor         = SurfaceContainerHigh,
                                labelColor             = OnSurfaceVariant,
                            ),
                            shape = androidx.compose.foundation.shape.RoundedCornerShape(0.dp),
                            border = FilterChipDefaults.filterChipBorder(
                                enabled = true, selected = showDocument,
                                borderColor = OutlineVariant, selectedBorderColor = Secondary,
                            ),
                        )
                    }

                    if (showDocument) {
                        Box(
                            Modifier
                                .fillMaxSize()
                                .padding(16.dp)
                                .verticalScroll(rememberScrollState()),
                        ) {
                            Text(s.rawText, style = MaterialTheme.typography.bodySmall, color = OnSurfaceVariant)
                        }
                    } else {
                        LazyColumn(
                            contentPadding = PaddingValues(16.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                            modifier = Modifier.fillMaxSize(),
                        ) {
                            item { SectionHeader("Clauses (${s.clauses.size})"); Spacer(Modifier.height(4.dp)) }
                            items(s.clauses) { clause -> ClauseRow(clause) }
                        }
                    }
                }

                // Floating query input bar
                GlassCard(
                    Modifier
                        .align(Alignment.BottomCenter)
                        .fillMaxWidth()
                        .imePadding()
                        .padding(12.dp),
                ) {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(8.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        OutlinedTextField(
                            value = queryText,
                            onValueChange = { queryText = it },
                            modifier = Modifier.weight(1f),
                            placeholder = { Text("Query this clause…", color = OnSurfaceVariant) },
                            textStyle = MaterialTheme.typography.bodySmall,
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedBorderColor = Secondary,
                                unfocusedBorderColor = OutlineVariant,
                                cursorColor = Secondary,
                            ),
                            shape = RoundedCornerShape(0.dp),
                            maxLines = 2,
                        )
                        IconButton(
                            onClick = { onNavigateToChat(queryText); queryText = "" },
                            modifier = Modifier.background(Secondary),
                        ) {
                            Icon(Icons.AutoMirrored.Filled.Send, null, tint = OnSecondaryFixed, modifier = Modifier.size(20.dp))
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ClauseRow(clause: Clause) {
    val strokeColor = when (clause.riskLevel) {
        RiskLevel.HIGH   -> Error
        RiskLevel.MEDIUM -> RiskMedium
        RiskLevel.LOW    -> Tertiary
    }
    val (icon, iconTint) = when (clause.riskLevel) {
        RiskLevel.HIGH   -> Icons.Filled.Warning to Error
        RiskLevel.MEDIUM -> Icons.Filled.Error to RiskMedium
        RiskLevel.LOW    -> Icons.Filled.CheckCircle to Tertiary
    }
    var expanded by remember { mutableStateOf(false) }
    Column(
        Modifier
            .fillMaxWidth()
            .background(SurfaceContainerLow)
            .startBorder(3.dp, strokeColor)
            .padding(start = 12.dp, top = 10.dp, bottom = 10.dp, end = 10.dp),
    ) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(icon, null, tint = iconTint, modifier = Modifier.size(20.dp))
            Column(Modifier.weight(1f)) {
                clause.section?.let {
                    Text(it, style = MaterialTheme.typography.labelLarge, color = strokeColor)
                }
                Text(
                    text = if (expanded) clause.text else clause.text.take(120) + if (clause.text.length > 120) "…" else "",
                    style = MaterialTheme.typography.bodySmall,
                    color = OnSurface,
                )
                if (clause.text.length > 120) {
                    TextButton(onClick = { expanded = !expanded }, contentPadding = PaddingValues(0.dp)) {
                        Text(if (expanded) "LESS" else "MORE", color = Secondary, style = MaterialTheme.typography.labelSmall)
                    }
                }
            }
            RiskBadge(clause.riskLevel)
        }

        if (clause.riskLevel == RiskLevel.HIGH) {
            Spacer(Modifier.height(8.dp))
            Box(
                Modifier
                    .fillMaxWidth()
                    .background(ErrorContainer.copy(alpha = 0.2f))
                    .startBorder(2.dp, Error.copy(alpha = 0.3f))
                    .padding(8.dp),
            ) {
                Text(
                    "Risk: This clause may limit your ability to recover damages.",
                    color = OnErrorContainer,
                    style = MaterialTheme.typography.bodySmall,
                )
            }
        }
    }
}

private fun Modifier.startBorder(width: androidx.compose.ui.unit.Dp, color: androidx.compose.ui.graphics.Color): Modifier =
    this.then(
        drawBehind {
            val widthPx = width.toPx()
            drawRect(color, size = androidx.compose.ui.geometry.Size(widthPx, size.height))
        }
    )
