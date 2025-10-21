package com.backend.springboot_backend.service;

import java.io.IOException;

import org.springframework.web.multipart.MultipartFile;

public interface ProcessImageService {

    String processImage(MultipartFile imageFile) throws IOException ;

}
