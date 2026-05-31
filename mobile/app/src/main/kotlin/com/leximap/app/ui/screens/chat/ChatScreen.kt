package com.leximap.app.ui.screens.chat

import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.StartOffset
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.font.FontFamily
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
    var showJurisdictionPicker by remember { mutableStateOf(false) }

    LaunchedEffect(state.messages.size) {
        if (state.messages.isNotEmpty()) listState.animateScrollToItem(state.messages.size - 1)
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
            title = "Chat",
            actions = {
                IconButton(onClick = { showJurisdictionPicker = true }) {
                    Icon(Icons.Filled.Folder, null, tint = Secondary)
                }
                PlainEnglishToggle(state.plainEnglish, { viewModel.togglePlainEnglish() })
            },
        )

        if (state.jurisdictions.isNotEmpty()) {
            val currentJurisdiction = state.jurisdictions.find { it.id == viewModel.selectedJurisdictionId }
            Box(
                Modifier
                    .fillMaxWidth()
                    .clickable { showJurisdictionPicker = true }
                    .background(Secondary.copy(alpha = 0.1f))
                    .padding(12.dp),
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Icon(Icons.Filled.Folder, null, tint = Secondary, modifier = Modifier.size(18.dp))
                    Text(
                        currentJurisdiction?.name ?: "Select Jurisdiction",
                        style = MaterialTheme.typography.labelMedium,
                        color = Secondary,
                    )
                }
            }

            if (showJurisdictionPicker) {
                AlertDialog(
                    onDismissRequest = { showJurisdictionPicker = false },
                    containerColor = SurfaceContainerHigh,
                    title = { Text("Select Jurisdiction", color = OnSurface) },
                    text = {
                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            state.jurisdictions.forEach { j ->
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clickable {
                                            viewModel.selectJurisdiction(j.id)
                                            showJurisdictionPicker = false
                                        }
                                        .padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                                ) {
                                    RadioButton(
                                        selected = j.id == viewModel.selectedJurisdictionId,
                                        onClick = {
                                            viewModel.selectJurisdiction(j.id)
                                            showJurisdictionPicker = false
                                        },
                                        colors = RadioButtonDefaults.colors(selectedColor = Secondary),
                                    )
                                    Text(j.name, style = MaterialTheme.typography.bodyMedium, color = OnSurface)
                                }
                            }
                        }
                    },
                    confirmButton = {
                        TextButton(onClick = { showJurisdictionPicker = false }) {
                            Text("Done", color = Secondary, style = MaterialTheme.typography.labelSmall)
                        }
                    },
                )
            }
        }

        LazyColumn(
            state = listState,
            modifier = Modifier.weight(1f).padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            contentPadding = PaddingValues(vertical = 8.dp),
        ) {
            if (state.messages.isNotEmpty()) {
                items(state.messages) { msg -> MessageBubble(msg) }
            }

            if (state.isLoading) {
                item {
                    TypingIndicator()
                }
            }
            state.error?.let { err ->
                item { Text(err, color = Error, style = MaterialTheme.typography.bodySmall) }
            }
        }

        ChatInputBar(onSend = { viewModel.sendMessage(it) }, onAttach = {})
    }
}

@Composable
private fun SessionPill() {
    Box(
        Modifier
            .fillMaxWidth()
            .background(SurfaceContainer.copy(alpha = 0.7f), shape = RoundedCornerShape(50.dp))
            .padding(12.dp),
        contentAlignment = Alignment.Center,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.Center) {
            Icon(Icons.Filled.Lock, null, tint = Tertiary, modifier = Modifier.size(16.dp))
            Spacer(Modifier.width(8.dp))
            Text(
                "Analysis Session Initialized",
                style = MaterialTheme.typography.labelSmall,
                color = OnSurfaceVariant,
                fontFamily = FontFamily.Monospace,
            )
        }
    }
}

@Composable
private fun MessageBubble(msg: ChatMessage) {
    Column(Modifier.fillMaxWidth(), horizontalAlignment = if (msg.isUser) Alignment.End else Alignment.Start) {
        if (!msg.isUser) {
            GlassCard(Modifier.widthIn(max = 300.dp)) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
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
        } else {
            Box(
                Modifier
                    .clip(ChipShape)
                    .background(Secondary.copy(alpha = 0.2f))
                    .border(1.dp, Secondary.copy(alpha = 0.4f), ChipShape)
                    .padding(12.dp)
                    .widthIn(max = 280.dp),
            ) {
                Text(msg.content, style = MaterialTheme.typography.bodyMedium, color = OnSurface)
            }
        }
    }
}

@Composable
private fun TypingIndicator() {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        repeat(3) { i ->
            val infiniteTransition = rememberInfiniteTransition(label = "typing")
            val alpha by infiniteTransition.animateFloat(
                initialValue = 0.3f,
                targetValue = 1f,
                animationSpec = infiniteRepeatable(
                    animation = tween(durationMillis = 600),
                    repeatMode = RepeatMode.Reverse,
                    initialStartOffset = StartOffset(i * 200),
                ),
                label = "alpha",
            )
            Box(
                Modifier
                    .size(6.dp)
                    .background(Primary, shape = RoundedCornerShape(3.dp))
                    .alpha(alpha)
            )
        }
    }
}

@Composable
private fun ChatInputBar(onSend: (String) -> Unit, onAttach: () -> Unit) {
    var text by remember { mutableStateOf("") }
    Column(
        Modifier
            .fillMaxWidth()
            .background(
                Brush.verticalGradient(
                    colors = listOf(BgGradientTop, BgGradientBottom)
                )
            )
            .navigationBarsPadding()
            .imePadding()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Box(
            Modifier
                .fillMaxWidth()
                .background(Secondary.copy(alpha = 0.1f), shape = RoundedCornerShape(12.dp))
                .border(1.dp, Secondary.copy(alpha = 0.3f), RoundedCornerShape(12.dp))
                .padding(12.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("💡", fontSize = MaterialTheme.typography.labelSmall.fontSize)
                Text(
                    "Ask legal questions to optimize token usage",
                    style = MaterialTheme.typography.labelSmall,
                    color = Secondary,
                )
            }
        }

        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            OutlinedTextField(
                value = text,
                onValueChange = { text = it },
                modifier = Modifier.weight(1f),
                placeholder = { Text("Ask a legal question…", color = OnSurfaceVariant) },
                textStyle = MaterialTheme.typography.bodyMedium,
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = Secondary,
                    unfocusedBorderColor = OutlineVariant,
                    cursorColor = Secondary,
                    focusedTextColor = OnSurface,
                    unfocusedTextColor = OnSurface,
                ),
                shape = InputShape,
                maxLines = 4,
            )
            IconButton(
                onClick = { onSend(text); text = "" },
                modifier = Modifier.size(44.dp),
            ) {
                Icon(Icons.AutoMirrored.Filled.Send, null, tint = ButtonFill, modifier = Modifier.size(22.dp))
            }
        }
    }
}
