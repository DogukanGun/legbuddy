package com.leximap.app.data.remote.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class CitationDto(
    @SerialName("chunk_id") val chunkId: String,
    val source: String,
    val section: String = "",
    @SerialName("text_excerpt") val textExcerpt: String,
    val score: Float,
)
