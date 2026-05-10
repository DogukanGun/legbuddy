package com.leximap.app.ui.screens.chat

import com.leximap.app.domain.model.ChatMessage
import com.leximap.app.domain.model.Jurisdiction

data class ChatUiState(
    val jurisdictions: List<Jurisdiction> = emptyList(),
    val messages: List<ChatMessage> = emptyList(),
    val streamingContent: String = "",
    val isLoading: Boolean = false,
    val error: String? = null,
    val plainEnglish: Boolean = false,
)
