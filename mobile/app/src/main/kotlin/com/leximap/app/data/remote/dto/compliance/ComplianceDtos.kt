package com.leximap.app.data.remote.dto.compliance

import com.leximap.app.data.remote.dto.CitationDto
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ComplianceRequestDto(val question: String)

@Serializable
data class ComplianceFindingDto(
    val status: String,
    val issue: String,
    @SerialName("relevant_law") val relevantLaw: String? = null,
    val recommendation: String? = null,
)

@Serializable
data class ComplianceAnalysisDto(
    val compliant: Boolean,
    val summary: String,
    val findings: List<ComplianceFindingDto>,
)

@Serializable
data class ComplianceResponseDto(
    @SerialName("document_name") val documentName: String,
    @SerialName("jurisdiction_id") val jurisdictionId: String,
    @SerialName("jurisdiction_name") val jurisdictionName: String,
    val question: String,
    val analysis: ComplianceAnalysisDto,
    val citations: List<CitationDto>,
)
