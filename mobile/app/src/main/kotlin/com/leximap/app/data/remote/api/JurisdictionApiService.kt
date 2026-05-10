package com.leximap.app.data.remote.api

import com.leximap.app.data.remote.dto.jurisdiction.IngestStartedDto
import com.leximap.app.data.remote.dto.jurisdiction.IngestStatusDto
import com.leximap.app.data.remote.dto.jurisdiction.JurisdictionCreateDto
import com.leximap.app.data.remote.dto.jurisdiction.JurisdictionResponseDto
import com.leximap.app.data.remote.dto.rag.QueryRequestDto
import com.leximap.app.data.remote.dto.rag.QueryResponseDto
import okhttp3.MultipartBody
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.Path
import retrofit2.http.Query

interface JurisdictionApiService {
    @GET("api/jurisdictions")
    suspend fun listJurisdictions(): Response<List<JurisdictionResponseDto>>

    @POST("api/jurisdictions")
    suspend fun createJurisdiction(@Body body: JurisdictionCreateDto): Response<JurisdictionResponseDto>

    @DELETE("api/jurisdictions/{id}")
    suspend fun deleteJurisdiction(@Path("id") id: String): Response<Unit>

    @Multipart
    @POST("api/jurisdictions/{id}/ingest/pdf")
    suspend fun ingestPdf(
        @Path("id") jurisdictionId: String,
        @Part file: MultipartBody.Part,
    ): Response<IngestStartedDto>

    @GET("api/jurisdictions/{jId}/ingest/status/{ingestId}")
    suspend fun ingestStatus(
        @Path("jId") jurisdictionId: String,
        @Path("ingestId") ingestId: String,
    ): Response<IngestStatusDto>

    @POST("api/jurisdictions/{jId}/query")
    suspend fun query(
        @Path("jId") jurisdictionId: String,
        @Body body: QueryRequestDto,
    ): Response<QueryResponseDto>
}
