package com.leximap.app.data.remote.api

import com.leximap.app.data.remote.dto.compliance.ComplianceResponseDto
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.Response
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.Path

interface ComplianceApiService {
    @Multipart
    @POST("api/jurisdictions/{jurisdictionId}/compliance/check")
    suspend fun checkCompliance(
        @Path("jurisdictionId") jurisdictionId: String,
        @Part file: MultipartBody.Part,
        @Part("question") question: RequestBody,
    ): Response<ComplianceResponseDto>
}
