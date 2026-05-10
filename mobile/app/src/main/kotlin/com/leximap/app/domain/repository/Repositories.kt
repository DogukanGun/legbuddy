package com.leximap.app.domain.repository

import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.model.ChatMessage
import com.leximap.app.domain.model.IngestStatus
import com.leximap.app.domain.model.Jurisdiction
import com.leximap.app.domain.model.User

interface AuthRepository {
    suspend fun register(email: String, password: String, username: String): ApiResult<Unit>
    suspend fun login(username: String, password: String): ApiResult<String>
    suspend fun me(): ApiResult<User>
    suspend fun logout()
}

interface JurisdictionRepository {
    suspend fun listJurisdictions(): ApiResult<List<Jurisdiction>>
    suspend fun createJurisdiction(name: String, description: String?): ApiResult<Jurisdiction>
    suspend fun deleteJurisdiction(id: String): ApiResult<Unit>
    suspend fun ingestPdf(jurisdictionId: String, fileBytes: ByteArray, filename: String): ApiResult<String>
    suspend fun ingestStatus(jurisdictionId: String, ingestId: String): ApiResult<IngestStatus>
    suspend fun query(jurisdictionId: String, query: String, plainEnglish: Boolean): ApiResult<ChatMessage>
}

interface DocumentRepository {
    suspend fun listDocuments(jurisdictionId: String): ApiResult<List<com.leximap.app.domain.model.Document>>
}
