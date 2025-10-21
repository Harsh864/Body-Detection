package com.backend.springboot_backend.controller;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import com.backend.springboot_backend.service.ProcessImageService;

@RestController
@RequestMapping("/accept-image")
public class AcceptImageController {
    private final ProcessImageService imageService;

    public AcceptImageController(ProcessImageService imageService) {
        this.imageService = imageService;
    }

    @CrossOrigin(origins = "http://localhost:4200")
    @PostMapping("/analyze")
    public ResponseEntity<?> analyze(@RequestParam("image") MultipartFile image) {
        try {
            Object result = imageService.processImage(image);
            return ResponseEntity.ok().contentType(MediaType.APPLICATION_JSON).body(result);
        } catch (Exception e) {
            return ResponseEntity.status(500).body("{\"error\": \"" + e.getMessage() + "\"}");
        }
    }

}
