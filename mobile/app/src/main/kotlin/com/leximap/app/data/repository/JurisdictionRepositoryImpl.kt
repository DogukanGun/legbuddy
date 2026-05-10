package com.leximap.app.data.repository

import com.leximap.app.core.network.ApiResult
import com.leximap.app.core.network.safeApiCall
import com.leximap.app.data.remote.api.JurisdictionApiService
import com.leximap.app.data.remote.dto.jurisdiction.JurisdictionCreateDto
import com.leximap.app.data.remote.dto.rag.QueryRequestDto
import com.leximap.app.domain.model.ChatMessage
import com.leximap.app.domain.model.Citation
import com.leximap.app.domain.model.IngestStatus
import com.leximap.app.domain.model.Jurisdiction
import com.leximap.app.domain.repository.JurisdictionRepository
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.UUID
import javax.inject.Inject

class JurisdictionRepositoryImpl @Inject constructor(
    private val api: JurisdictionApiService,
) : JurisdictionRepository {

    override suspend fun listJurisdictions(): ApiResult<List<Jurisdiction>> {
        val result = safeApiCall { api.listJurisdictions() }
        return when (result) {
            is ApiResult.Success -> ApiResult.Success(result.data.map {
                Jurisdiction(it.id, it.name, it.description, it.createdAt)
            })
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }

    override suspend fun createJurisdiction(name: String, description: String?): ApiResult<Jurisdiction> {
        val result = safeApiCall { api.createJurisdiction(JurisdictionCreateDto(name, description)) }
        return when (result) {
            is ApiResult.Success -> ApiResult.Success(
                Jurisdiction(result.data.id, result.data.name, result.data.description, result.data.createdAt)
            )
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }

    override suspend fun deleteJurisdiction(id: String): ApiResult<Unit> =
        safeApiCall { api.deleteJurisdiction(id) }

    override suspend fun ingestPdf(jurisdictionId: String, fileBytes: ByteArray, filename: String): ApiResult<String> {
        val requestBody = fileBytes.toRequestBody("application/pdf".toMediaTypeOrNull())
        val part = MultipartBody.Part.createFormData("file", filename, requestBody)
        val result = safeApiCall { api.ingestPdf(jurisdictionId, part) }
        return when (result) {
            is ApiResult.Success -> ApiResult.Success(result.data.ingestId)
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }

    override suspend fun ingestStatus(jurisdictionId: String, ingestId: String): ApiResult<IngestStatus> {
        val result = safeApiCall { api.ingestStatus(jurisdictionId, ingestId) }
        return when (result) {
            is ApiResult.Success -> ApiResult.Success(
                IngestStatus(
                    ingestId = result.data.ingestId,
                    status = result.data.status,
                    progress = result.data.progress ?: 0f,
                    filename = result.data.filename,
                    message = result.data.message,
                )
            )
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }

    override suspend fun query(jurisdictionId: String, query: String, plainEnglish: Boolean): ApiResult<ChatMessage> {
        val result = safeApiCall { api.query(jurisdictionId, QueryRequestDto(query, jurisdictionId, plainEnglish)) }
        return when (result) {
            is ApiResult.Success -> ApiResult.Success(
                ChatMessage(
                    id = UUID.randomUUID().toString(),
                    content = result.data.answer,
                    isUser = false,
                    citations = result.data.citations.map { Citation(it.source, it.text, it.page, it.score) },
                )
            )
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }
}
