package com.leximap.app.data.repository

import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.model.Document
import com.leximap.app.domain.repository.DocumentRepository
import javax.inject.Inject

class DocumentRepositoryImpl @Inject constructor() : DocumentRepository {
    override suspend fun listDocuments(jurisdictionId: String): ApiResult<List<Document>> =
        ApiResult.Success(emptyList())
}
