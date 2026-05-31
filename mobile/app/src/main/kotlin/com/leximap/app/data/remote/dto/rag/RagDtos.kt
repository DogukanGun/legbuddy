package com.leximap.app.data.remote.dto.rag

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class QueryRequestDto(
    val message: String,
    @SerialName("jurisdiction_id") val jurisdictionId: String? = null,
    @SerialName("plain_english") val plainEnglish: Boolean = false,
)

@Serializable
data class CitationDto(
    val source: String,
    @SerialName("text_excerpt") val text: String,
    val page: Int? = null,
    val score: Float? = null,
)

@Serializable
data class QueryResponseDto(
    @SerialName("response") val answer: String,
    val citations: List<CitationDto> = emptyList(),
    @SerialName("plain_english") val plainEnglish: Boolean = false,
)

@Serializable
data class ClauseDto(
    val id: String,
    val text: String,
    @SerialName("risk_level") val riskLevel: String,  // LOW, MEDIUM, HIGH
    val summary: String? = null,
    val section: String? = null,
)
