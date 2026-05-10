package com.leximap.app.ui.screens.chat

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.domain.model.ChatMessage
import com.leximap.app.ui.components.*
import com.leximap.app.ui.theme.*

@Composable
fun ChatScreen(
    jurisdictionId: String,
    viewModel: ChatViewModel = hiltViewModel(),
) {
    LaunchedEffect(jurisdictionId) { viewModel.setInitialJurisdiction(jurisdictionId) }

    val state by viewModel.uiState.collectAsStateWithLifecycle()
    val listState = rememberLazyListState()

    LaunchedEffect(state.messages.size) {
        if (state.messages.isNotEmpty()) listState.animateScrollToItem(state.messages.size - 1)
    }

    Column(Modifier.fillMaxSize().background(Background)) {
        LexiTopBar(
            title = "Analysis Chat",
            actions = { PlainEnglishToggle(state.plainEnglish, { viewModel.togglePlainEnglish() }) },
        )
        HorizontalDivider(color = OutlineVariant, thickness = 1.dp)

        // Jurisdiction selector
        Row(
            Modifier
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp, vertical = 8.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            state.jurisdictions.forEach { j ->
                val selected = j.id == viewModel.selectedJurisdictionId
                FilterChip(
                    selected = selected,
                    onClick  = { viewModel.selectedJurisdictionId = j.id },
                    label    = { Text(j.name, style = MaterialTheme.typography.labelSmall) },
                    colors   = FilterChipDefaults.filterChipColors(
                        selectedContainerColor     = SecondaryContainer,
                        selectedLabelColor         = Secondary,
                        containerColor             = SurfaceContainerHigh,
                        labelColor                 = OnSurfaceVariant,
                    ),
                    border = FilterChipDefaults.filterChipBorder(
                        enabled         = true,
                        selected        = selected,
                        borderColor     = OutlineVariant,
                        selectedBorderColor = Secondary,
                    ),
                    shape = RoundedCornerShape(0.dp),
                )
            }
        }

        LazyColumn(
            state = listState,
            modifier = Modifier.weight(1f).padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            contentPadding = PaddingValues(vertical = 8.dp),
        ) {
            items(state.messages) { msg -> MessageBubble(msg) }
            if (state.isLoading) {
                item {
                    Row(Modifier.fillMaxWidth()) {
                        CircularProgressIndicator(
                            color = Secondary,
                            modifier = Modifier.size(20.dp),
                            strokeWidth = 2.dp,
                        )
                    }
                }
            }
            state.error?.let { err ->
                item { Text(err, color = Error, style = MaterialTheme.typography.bodySmall) }
            }
        }

        ChatInputBar(onSend = { viewModel.sendMessage(it) })
    }
}

@Composable
private fun MessageBubble(msg: ChatMessage) {
    val arrangement = if (msg.isUser) Arrangement.End else Arrangement.Start
    Column(Modifier.fillMaxWidth(), horizontalAlignment = if (msg.isUser) Alignment.End else Alignment.Start) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = arrangement) {
            if (msg.isUser) {
                Box(
                    Modifier
                        .background(SecondaryContainer)
                        .padding(12.dp)
                        .widthIn(max = 280.dp),
                ) {
                    Text(msg.content, style = MaterialTheme.typography.bodyMedium, color = OnSurface)
                }
            } else {
                GlassCard(Modifier.widthIn(max = 300.dp)) {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(msg.content, style = MaterialTheme.typography.bodyMedium, color = OnSurface)
                        if (msg.citations.isNotEmpty()) {
                            Row(
                                Modifier.horizontalScroll(rememberScrollState()),
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                msg.citations.forEachIndexed { i, c ->
                                    FactCiteChip(label = "§${i + 1}")
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ChatInputBar(onSend: (String) -> Unit) {
    var text by remember { mutableStateOf("") }
    Row(
        Modifier
            .fillMaxWidth()
            .background(SurfaceContainerLow)
            .navigationBarsPadding()
            .imePadding()
            .padding(horizontal = 16.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        OutlinedTextField(
            value = text,
            onValueChange = { text = it },
            modifier = Modifier.weight(1f),
            placeholder = { Text("Query the corpus…", color = OnSurfaceVariant, style = MaterialTheme.typography.labelLarge) },
            textStyle = MaterialTheme.typography.bodyMedium,
            colors = OutlinedTextFieldDefaults.colors(
                focusedBorderColor   = Secondary,
                unfocusedBorderColor = OutlineVariant,
                cursorColor          = Secondary,
                focusedTextColor     = OnSurface,
                unfocusedTextColor   = OnSurface,
            ),
            shape = RoundedCornerShape(0.dp),
            maxLines = 4,
        )
        IconButton(
            onClick = { onSend(text); text = "" },
            modifier = Modifier.background(SecondaryContainer),
        ) {
            Icon(Icons.AutoMirrored.Filled.Send, null, tint = Secondary)
        }
    }
}
