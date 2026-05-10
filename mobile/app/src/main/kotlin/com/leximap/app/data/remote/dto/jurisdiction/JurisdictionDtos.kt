package com.leximap.app.data.remote.dto.jurisdiction

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class JurisdictionResponseDto(
    val id: String,
    val name: String,
    val description: String? = null,
    @SerialName("created_at") val createdAt: String? = null,
)

@Serializable
data class JurisdictionCreateDto(
    val name: String,
    val description: String? = null,
)

@Serializable
data class IngestStartedDto(
    @SerialName("ingest_id") val ingestId: String,
    val status: String,
)

@Serializable
data class IngestStatusDto(
    @SerialName("ingest_id") val ingestId: String,
    val status: String,
    val progress: Float? = null,
    val filename: String? = null,
    val message: String? = null,
)

@Serializable
data class ScrapeJobResponseDto(
    val id: String,
    val source: String,
    val status: String,
    @SerialName("jurisdiction_id") val jurisdictionId: String? = null,
    @SerialName("created_at") val createdAt: String? = null,
)
