package com.leximap.app.data.remote.dto.search

import com.leximap.app.data.remote.dto.CitationDto
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class SearchRequestDto(
    val query: String,
    @SerialName("jurisdiction_ids") val jurisdictionIds: List<String> = emptyList(),
    @SerialName("max_results_per_jurisdiction") val maxResultsPerJurisdiction: Int = 5,
)

@Serializable
data class SearchResultDto(
    @SerialName("jurisdiction_id") val jurisdictionId: String,
    @SerialName("jurisdiction_name") val jurisdictionName: String,
    val response: String,
    val citations: List<CitationDto>,
    @SerialName("task_type") val taskType: String? = null,
    val error: String? = null,
)

@Serializable
data class SearchResponseDto(
    val query: String,
    val results: List<SearchResultDto>,
)
