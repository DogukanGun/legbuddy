package com.leximap.app.domain.model

data class User(val id: String, val email: String, val username: String)

data class Jurisdiction(
    val id: String,
    val name: String,
    val description: String? = null,
    val createdAt: String? = null,
)

data class IngestStatus(
    val ingestId: String,
    val status: String,
    val progress: Float = 0f,
    val filename: String? = null,
    val message: String? = null,
) {
    val isDone get() = status.uppercase() in listOf("DONE", "COMPLETED", "READY")
    val isError get() = status.uppercase() in listOf("ERROR", "FAILED")
}

enum class RiskLevel { LOW, MEDIUM, HIGH }

data class Clause(
    val id: String,
    val text: String,
    val riskLevel: RiskLevel,
    val summary: String? = null,
    val section: String? = null,
)

data class Citation(
    val source: String,
    val text: String,
    val page: Int? = null,
    val score: Float? = null,
)

data class ChatMessage(
    val id: String,
    val content: String,
    val isUser: Boolean,
    val citations: List<Citation> = emptyList(),
    val isStreaming: Boolean = false,
)

data class Alert(
    val id: String,
    val title: String,
    val description: String,
    val riskLevel: RiskLevel,
    val timestamp: String,
)

data class Document(
    val id: String,
    val name: String,
    val jurisdictionId: String,
    val status: String,
    val createdAt: String? = null,
    val pageCount: Int? = null,
)
