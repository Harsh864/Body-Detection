package com.backend.springboot_backend.service.impl;

import com.backend.springboot_backend.service.ProcessImageService;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@Service
public class ProcessImageServiceImpl implements ProcessImageService {

    private final RestTemplate restTemplate;

    @Value("${python.api.url}")
    private String pythonApiUrl;

    public ProcessImageServiceImpl(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    @Override
    public String processImage(MultipartFile imageData) throws IOException {

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        // Use a ByteArrayResource to send the file bytes with a filename
        ByteArrayResource resource = new ByteArrayResource(imageData.getBytes()) {
            @Override
            public String getFilename() {
                return imageData.getOriginalFilename(); // Filename for the multipart request
            }
        };
        body.add("image", resource);

        HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

        // Expect a JSON object from Python and let Spring handle the serialization/deserialization.
        // This ensures the final response to the frontend is proper JSON.
        return restTemplate.postForObject(pythonApiUrl, requestEntity, String.class);
    }

}
